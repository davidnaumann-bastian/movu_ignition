from movu.http_udt_client import HttpUDTClient


class MovuLiftClient(HttpUDTClient):
	def __init__(self, base_url='http://localhost:3006', tag_provider='default', tag_root='MovuApi'):
		super(MovuLiftClient, self).__init__(
			base_url=base_url,
			tag_provider=tag_provider,
			tag_root=tag_root
		)

	def lift_moved_result(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/lift-moved'
		return self._request('POST', path, body, udt_type=None, tag_name='lift_moved_result', tag_path=tag_path, query=None)

	def mission_result(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/mission-result'
		return self._request('POST', path, body, udt_type=None, tag_name='mission_result', tag_path=tag_path, query=None)

	def mission_validation_result(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/mission-validation'
		return self._request('POST', path, body, udt_type=None, tag_name='mission_validation_result', tag_path=tag_path, query=None)

	def lift_health(self, tag_path=None):
		path = '/movu-api/lift/v1/health'
		return self._request('GET', path, None, udt_type='MovuApi/MovuHealth', tag_name='lift_health', tag_members={'apiStatus': None, 'healthChecks': {'__item_udt_type__': 'MovuApi/MovuHealthCheck', '__item_members__': {'name': None, 'status': None}}}, tag_path=tag_path, query=None)

	def lift_load_moved(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/lift-load-moved'
		return self._request('POST', path, body, udt_type=None, tag_name='lift_load_moved', tag_path=tag_path, query=None)

	def lift_state_change(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/lift-state-changed'
		return self._request('POST', path, body, udt_type=None, tag_name='lift_state_change', tag_path=tag_path, query=None)

	def lift_status_update(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/lift-status-update'
		return self._request('POST', path, body, udt_type=None, tag_name='lift_status_update', tag_path=tag_path, query=None)

	def lift_delivery(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/lift-delivery'
		return self._request('POST', path, body, udt_type='MovuApi/LiftMission', tag_name='lift_delivery', tag_members={'missionId': None, 'destination': None, 'intendedDelivery': None, 'handlingType': None}, tag_path=tag_path, query=None)

	def lift_pickup(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/lift-pickup'
		return self._request('POST', path, body, udt_type='MovuApi/LiftMission', tag_name='lift_pickup', tag_members={'missionId': None, 'destination': None, 'intendedDelivery': None, 'handlingType': None}, tag_path=tag_path, query=None)

	def position_state_changed(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/position-state-changed'
		return self._request('POST', path, body, udt_type=None, tag_name='position_state_changed', tag_path=tag_path, query=None)

	def position_status(self, body=None, tag_path=None):
		path = '/movu-api/lift/v1/position-status'
		return self._request('POST', path, body, udt_type='MovuApi/MovuPositionDetails', tag_name='position_status', tag_members={'disabled': None, 'barcode': None}, tag_path=tag_path, query=None)

