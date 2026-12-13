"""Helpers that raise and gate asynchronous Movu worker requests."""

import system.tag


REQUEST_ROOT = '[default]Movu/Channel1/Requests'
PLC_ROOT = '[default]MovuOpc/Inbound/LiftIN'


def raise_request(requester, resource, priority):
	"""Raise an idle worker request with the supplied routing metadata."""
	base = REQUEST_ROOT + '/' + requester
	paths = [
		base + '/Resource',
		base + '/Priority',
		base + '/State',
		base + '/Req'
	]
	qualities = system.tag.writeBlocking(
		paths,
		[resource, priority, 0, True]
	)
	bad_paths = [
		path
		for path, quality in zip(paths, qualities)
		if not quality.isGood()
	]
	if bad_paths:
		raise IOError(
			'Unable to raise Movu request: ' + ', '.join(bad_paths)
		)


def request_is_idle(requester):
	"""Return whether a request slot is not active."""
	paths = [
		REQUEST_ROOT + '/' + requester + '/Req',
		REQUEST_ROOT + '/' + requester + '/State'
	]
	values = system.tag.readBlocking(paths)
	for path, value in zip(paths, values):
		if not value.quality.isGood():
			raise IOError('Unable to read Movu request: ' + path)
	return not values[0].value and values[1].value == 0


def pickup_gate_holds():
	"""Return whether the PLC and mission state permit automatic pickup."""
	paths = [
		PLC_ROOT + '/AutoMode',
		PLC_ROOT + '/ManualMode',
		PLC_ROOT + '/ReadyForPickup',
		PLC_ROOT + '/LoadPresent',
		PLC_ROOT + '/LiftStatus',
		'[default]Movu/Channel1/State/CommOK',
		'[default]Movu/Inbound/Mission/Owner'
	]
	values = system.tag.readBlocking(paths)
	for path, value in zip(paths, values):
		if not value.quality.isGood():
			return False
	return (
		values[0].value and
		not values[1].value and
		values[2].value and
		not values[3].value and
		values[4].value == 1 and
		values[5].value and
		values[6].value == 0
	)


def status_due(_):
	"""Schedule a status request when its worker slot is idle."""
	if request_is_idle('Status'):
		raise_request('Status', 'lift-status-update', 2)


def health_due(_):
	"""Schedule a health request when its worker slot is idle."""
	if request_is_idle('Health'):
		raise_request('Health', 'health', 3)


def pickup_poll_due(_):
	"""Schedule a pickup request when polling is gated and the slot is idle."""
	if request_is_idle('Pickup') and pickup_gate_holds():
		raise_request('Pickup', 'lift-pickup', 4)
