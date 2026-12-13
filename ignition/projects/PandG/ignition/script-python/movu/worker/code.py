"""Priority-based worker for Movu requests stored in Ignition tags."""

import system.tag
import system.util

from movu.movu_lift_client import MovuLiftClient
from movu.movu_lift_opc_service import MovuLiftOpcService


REQUEST_ROOT = '[default]Movu/Channel1/Requests'
REQUESTERS = [
	'Pickup',
	'Delivery',
	'MissionValidation',
	'LiftMoved',
	'MissionResult',
	'Status',
	'Health',
	'LoadMoved'
]
LOGGER = system.util.getLogger('Movu.Worker')


def _service():
	"""Return the shared Movu OPC service, creating it on first use."""
	globals_dict = system.util.getGlobals()
	service = globals_dict.get('movu_channel_worker_service')
	if service is None:
		client = MovuLiftClient(
			base_url='http://pandg-mockoon:3006',
			lift_identifier='WH1INBLFT001'
		)
		service = MovuLiftOpcService(
			client,
			area='Inbound',
			channel='Channel1',
			tag_root='Movu',
			plc_tag_root='MovuOpc'
		)
		globals_dict['movu_channel_worker_service'] = service
	return service


def _read_requests():
	"""Read all configured request slots into dispatch-ready records."""
	paths = []
	for requester in REQUESTERS:
		base = REQUEST_ROOT + '/' + requester
		paths.extend([
			base + '/Req',
			base + '/State',
			base + '/Priority',
			base + '/Resource'
		])
	values = system.tag.readBlocking(paths)
	records = []
	offset = 0
	for requester in REQUESTERS:
		qualified = values[offset:offset + 4]
		offset += 4
		if any(not item.quality.isGood() for item in qualified):
			continue
		records.append({
			'name': requester,
			'req': qualified[0].value,
			'state': qualified[1].value,
			'priority': qualified[2].value,
			'resource': qualified[3].value
		})
	return records


def _dispatch(resource, service):
	"""Dispatch a resource name to the corresponding OPC service operation."""
	if resource == 'health':
		return service.lift_health()
	if resource == 'lift-status-update':
		return service.lift_status_update()
	if resource == 'lift-pickup':
		return service.lift_pickup()
	if resource == 'lift-delivery':
		return service.lift_delivery()
	if resource == 'mission-validation':
		return service.mission_validation()
	if resource == 'lift-moved':
		return service.lift_moved()
	if resource == 'mission-result':
		return service.mission_result()
	if resource == 'lift-load-moved':
		return service.lift_load_moved()
	raise ValueError('Unsupported Movu request resource: ' + str(resource))


def _publish(requester, status, state, reply):
	"""Publish a worker response and clear the request bit."""
	base = REQUEST_ROOT + '/' + requester
	paths = [
		base + '/HttpStatus',
		base + '/Reply',
		base + '/State',
		base + '/Req'
	]
	qualities = system.tag.writeBlocking(
		paths,
		[status, reply, state, False]
	)
	bad_paths = [
		path
		for path, quality in zip(paths, qualities)
		if not quality.isGood()
	]
	if bad_paths:
		raise IOError(
			'Unable to publish Movu worker result: ' +
			', '.join(bad_paths)
		)


def _after_success(resource):
	"""Raise follow-up work required after a successful operation."""
	if resource in ('lift-pickup', 'lift-delivery'):
		from movu.event_runtime import raise_request
		raise_request(
			'MissionValidation',
			'mission-validation',
			1
		)


def run(_=None):
	"""Process the highest-priority eligible request, if one exists."""
	eligible = [
		record
		for record in _read_requests()
		if record['req'] and record['state'] == 0
	]
	if not eligible:
		return
	record = min(eligible, key=lambda item: item['priority'])
	base = REQUEST_ROOT + '/' + record['name']
	system.tag.writeBlocking([base + '/State'], [2])
	try:
		response = _dispatch(record['resource'], _service())
		status = response.getStatusCode()
		_publish(
			record['name'],
			status,
			0 if 200 <= status < 300 else 4,
			getattr(response, 'text', '') or ''
		)
		if 200 <= status < 300:
			_after_success(record['resource'])
	except Exception as error:
		LOGGER.error(
			'Movu channel worker request failed for {0}: {1}'.format(
				record['resource'],
				error
			)
		)
		_publish(
			record['name'],
			0,
			4,
			str(error)
		)
