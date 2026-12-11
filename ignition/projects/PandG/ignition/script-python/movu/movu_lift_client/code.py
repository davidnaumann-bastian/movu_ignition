from movu.http_udt_client import HttpUDTClient


class MovuLiftClient(HttpUDTClient):
	def __init__(
		self,
		base_url='http://localhost:3006',
		tag_provider='default',
		tag_root='MovuApi',
		lift_identifier=''
	):
		super(MovuLiftClient, self).__init__(
			base_url=base_url,
			tag_provider=tag_provider,
			tag_root=tag_root
		)
		self.lift_identifier = lift_identifier

	def _checkpoint_result_body(
		self,
		result,
		mission_id,
		position,
		lift_identifier,
		error_code,
		error_message
	):
		error_details = []
		if result == 'Failure':
			error_details.append({
				'errorCode': error_code,
				'message': error_message
			})
		return {
			'missionId': mission_id,
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'position': position,
			'result': result,
			'errorDetails': error_details
		}

	def _lift_identifier(self, lift_identifier):
		if lift_identifier is None:
			return self.lift_identifier
		return lift_identifier

	def lift_moved(
		self,
		result='Success',
		mission_id=None,
		position=None,
		error_code=None,
		error_message=None,
		lift_identifier=None
	):
		path = '/movu-api/lift/v1/lift-moved'
		return self._request(
			'POST',
			path,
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
		path = '/movu-api/lift/v1/mission-result'
		return self._request(
			'POST',
			path,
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
		path = '/movu-api/lift/v1/mission-validation'
		return self._request(
			'POST',
			path,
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
		path = '/movu-api/lift/v1/health'
		return self._request('GET', path, None)

	def lift_load_moved(
		self,
		barcode,
		position=None,
		reason=None,
		lift_identifier=None
	):
		path = '/movu-api/lift/v1/lift-load-moved'
		return self._request(
			'POST',
			path,
			{
				'barcode': barcode,
				'liftIdentifier': self._lift_identifier(lift_identifier),
				'position': position,
				'reason': reason
			}
		)

	def lift_state_change(
		self,
		enabled,
		message=None,
		lift_identifier=None
	):
		path = '/movu-api/lift/v1/lift-state-changed'
		return self._request(
			'POST',
			path,
			{
				'liftIdentifier': self._lift_identifier(lift_identifier),
				'enabled': enabled,
				'message': message
			}
		)

	def lift_status_update(
		self,
		alarm_active,
		current_status,
		e_stop_pulled,
		message=None,
		lift_identifier=None
	):
		path = '/movu-api/lift/v1/lift-status-update'
		return self._request(
			'POST',
			path,
			{
				'liftIdentifier': self._lift_identifier(lift_identifier),
				'alarmActive': alarm_active,
				'currentStatus': current_status,
				'eStopPulled': e_stop_pulled,
				'message': message
			}
		)

	def lift_delivery(self, barcode=None, lift_identifier=None):
		path = '/movu-api/lift/v1/lift-delivery'
		return self._request('POST', path, {
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'barcode': barcode
		})

	def lift_pickup(self, barcode=None, lift_identifier=None):
		path = '/movu-api/lift/v1/lift-pickup'
		return self._request('POST', path, {
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'barcode': barcode
		})

	def position_state_changed(
		self,
		position,
		direction,
		enabled,
		message=None
	):
		path = '/movu-api/lift/v1/position-state-changed'
		return self._request('POST', path, {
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
		path = '/movu-api/lift/v1/position-status'
		return self._request('POST', path, {
			'position': position,
			'currentStatus': current_status,
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'barcode': barcode,
			'message': message
		})

