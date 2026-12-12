from movu.http_udt_client import HttpUDTClient


class MovuLiftClient(HttpUDTClient):
	API_ROOT = '/movu-api/lift/v1'

	def __init__(
		self,
		base_url='http://localhost:3006',
		tag_provider='default',
		tag_root='Movu',
		lift_identifier='',
		timeout=10000,
		http_client=None
	):
		super(MovuLiftClient, self).__init__(
			base_url=base_url,
			tag_provider=tag_provider,
			tag_root=tag_root,
			timeout=timeout,
			http_client=http_client
		)
		self.lift_identifier = lift_identifier

	def _resource(self, route):
		return self.API_ROOT + '/' + route

	def _lift_identifier(self, lift_identifier):
		if lift_identifier is None:
			return self.lift_identifier
		return lift_identifier

	def _post(self, route, body):
		return self._request('POST', self._resource(route), body)

	def _checkpoint_result_body(
		self,
		result,
		mission_id,
		position,
		lift_identifier,
		error_code,
		error_message
	):
		if result not in ('Success', 'Failure'):
			raise ValueError('Checkpoint result must be Success or Failure')
		body = {
			'missionId': mission_id,
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'position': position,
			'result': result
		}
		if result == 'Failure':
			if error_code is None or error_message is None:
				raise ValueError(
					'Checkpoint Failure requires error_code and error_message'
				)
			body['errorDetails'] = [{
				'errorCode': str(error_code),
				'message': error_message
			}]
		return body

	def lift_moved(
		self,
		result='Success',
		mission_id=None,
		position=None,
		error_code=None,
		error_message=None,
		lift_identifier=None
	):
		return self._post(
			'lift-moved',
			self._checkpoint_result_body(
				result,
				mission_id,
				position,
				lift_identifier,
				error_code,
				error_message
			)
		)

	def mission_result(
		self,
		result='Success',
		mission_id=None,
		position=None,
		error_code=None,
		error_message=None,
		lift_identifier=None
	):
		return self._post(
			'mission-result',
			self._checkpoint_result_body(
				result,
				mission_id,
				position,
				lift_identifier,
				error_code,
				error_message
			)
		)

	def mission_validation(
		self,
		result='Success',
		mission_id=None,
		position=None,
		error_code=None,
		error_message=None,
		lift_identifier=None
	):
		return self._post(
			'mission-validation',
			self._checkpoint_result_body(
				result,
				mission_id,
				position,
				lift_identifier,
				error_code,
				error_message
			)
		)

	def lift_health(self):
		return self._request('GET', self._resource('health'))

	def lift_load_moved(
		self,
		barcode,
		position=None,
		reason=None,
		lift_identifier=None
	):
		return self._post('lift-load-moved', {
			'barcode': barcode,
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'position': position,
			'reason': reason
		})

	def lift_state_change(
		self,
		enabled,
		message=None,
		lift_identifier=None
	):
		return self._post('lift-state-changed', {
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'enabled': enabled,
			'message': message
		})

	def lift_status_update(
		self,
		alarm_active,
		current_status,
		e_stop_pulled,
		message=None,
		lift_identifier=None
	):
		body = {
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'alarmActive': alarm_active,
			'currentStatus': current_status,
			'eStopPulled': e_stop_pulled
		}
		if message is not None:
			body['message'] = message
		return self._post('lift-status-update', body)

	def lift_delivery(self, barcode=None, lift_identifier=None):
		return self._post('lift-delivery', {
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'barcode': barcode
		})

	def lift_pickup(self, barcode='', lift_identifier=None):
		return self._post('lift-pickup', {
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'barcode': ''
		})

	def position_state_changed(
		self,
		position,
		direction,
		enabled,
		message=''
	):
		return self._post('position-state-changed', {
			'position': position,
			'direction': direction,
			'enabled': enabled,
			'message': message
		})

	def position_status(
		self,
		position,
		current_status,
		barcode=None,
		message=None,
		lift_identifier=None
	):
		body = {
			'position': position,
			'currentStatus': current_status
		}
		identifier = self._lift_identifier(lift_identifier)
		if identifier:
			body['liftIdentifier'] = identifier
		if barcode:
			body['barcode'] = barcode
		return self._post('position-status', body)
