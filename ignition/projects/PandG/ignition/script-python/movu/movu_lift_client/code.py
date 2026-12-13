"""HTTP client for the Movu lift API."""

from movu.http_udt_client import HttpUDTClient


class MovuLiftClient(HttpUDTClient):
	"""Build requests for the Movu lift API routes."""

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
		"""Configure the API endpoint and default lift identifier."""
		super(MovuLiftClient, self).__init__(
			base_url=base_url,
			tag_provider=tag_provider,
			tag_root=tag_root,
			timeout=timeout,
			http_client=http_client
		)
		self.lift_identifier = lift_identifier

	def _resource(self, route):
		"""Return the full API resource path for a route."""
		return self.API_ROOT + '/' + route

	def _lift_identifier(self, lift_identifier):
		"""Return an explicit identifier or the configured default."""
		if lift_identifier is None:
			return self.lift_identifier
		return lift_identifier

	def _post(self, route, body):
		"""Post a body to a lift API route."""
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
		"""Build the common body for a mission checkpoint request."""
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
		"""Report that a lift reached a mission checkpoint."""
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
		"""Report the final result of a mission."""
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
		"""Report mission validation for the current checkpoint."""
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
		"""Request the Movu lift service health."""
		return self._request('GET', self._resource('health'))

	def lift_load_moved(
		self,
		barcode,
		position=None,
		reason=None,
		lift_identifier=None
	):
		"""Report that a load moved at the lift."""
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
		"""Report a change to the lift's enabled state."""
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
		"""Report the lift's current operating status."""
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
		"""Request delivery of a load identified by its barcode."""
		return self._post('lift-delivery', {
			'liftIdentifier': self._lift_identifier(lift_identifier),
			'barcode': barcode
		})

	def lift_pickup(self, barcode='', lift_identifier=None):
		"""Request pickup of the next available load."""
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
		"""Report an enabled-state change for a physical position."""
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
		"""Report the current status of a physical position."""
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
