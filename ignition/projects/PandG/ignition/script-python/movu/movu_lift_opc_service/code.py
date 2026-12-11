import system.tag
import system.util
import time


class MovuLiftOpcService(object):
	def __init__(self, client):
		self.client = client

	def _member_path(self, tag_path, member):
		return tag_path.rstrip('/ ') + '/' + member

	def _read_values(self, tag_path, members):
		paths = [self._member_path(tag_path, member) for member in members]
		qualified_values = system.tag.readBlocking(paths)
		values = {}
		bad_paths = []
		for index, member in enumerate(members):
			qualified_value = qualified_values[index]
			quality = qualified_value.quality
			if not quality.isGood():
				bad_paths.append(paths[index])
			values[member] = qualified_value.value
		if bad_paths:
			raise IOError('Unable to read Movu request tags: ' + ', '.join(bad_paths))
		return values

	def _is_success(self, response):
		status_code = response.getStatusCode()
		return 200 <= status_code < 300

	def _write_response(self, response, tag_path, members):
		if not self._is_success(response) or response.data is None:
			return
		paths = []
		values = []
		missing_members = []
		for response_member, tag_member, encode_json, required in members:
			if response_member not in response.data:
				if required:
					missing_members.append(response_member)
				continue
			value = response.data[response_member]
			if encode_json:
				value = system.util.jsonEncode(value)
			paths.append(self._member_path(tag_path, tag_member))
			values.append(value)
		if missing_members:
			raise ValueError(
				'Movu response is missing required fields: ' +
				', '.join(missing_members)
			)
		if not paths:
			return
		qualities = system.tag.writeBlocking(paths, values)
		bad_paths = []
		for path, quality in zip(paths, qualities):
			if not quality.isGood():
				bad_paths.append(path)
		if bad_paths:
			raise IOError('Unable to write Movu response tags: ' + ', '.join(bad_paths))

	def lift_status_update(self, tag_path):
		values = self._read_values(tag_path, [
			'LiftIdentifier',
			'CurrentStatus',
			'EStopPulled',
			'AlarmActive',
			'Message'
		])
		return self.client.lift_status_update(
			alarm_active=values['AlarmActive'],
			current_status=values['CurrentStatus'],
			e_stop_pulled=values['EStopPulled'],
			message=values['Message'],
			lift_identifier=values['LiftIdentifier']
		)

	def lift_health(self, tag_path):
		response = self.client.lift_health()
		self._write_response(response, tag_path, [
			('apiStatus', 'ApiStatus', False, True),
			('healthChecks', 'HealthChecks', True, True)
		])
		return response

	def lift_pickup(self, tag_path):
		""" Takes tag path and retries lift pickup until 200 """
		values = self._read_values(tag_path, [
			'LiftIdentifier',
			'Barcode'
		])
		response = self.client.lift_pickup(
			barcode=values['Barcode'],
			lift_identifier=values['LiftIdentifier']
		)
		self._write_response(response, tag_path, [
			('missionId', 'MissionId', False, True),
			('destination', 'Destination', False, True),
			('intendedDelivery', 'IntendedDelivery', False, True),
			('handlingType', 'HandlingType', False, True)
		])
		return response

	def lift_delivery(self, tag_path):
		values = self._read_values(tag_path, [
			'LiftIdentifier',
			'Barcode'
		])
		response = self.client.lift_delivery(
			barcode=values['Barcode'],
			lift_identifier=values['LiftIdentifier']
		)
		self._write_response(response, tag_path, [
			('missionId', 'MissionId', False, True),
			('destination', 'Destination', False, True),
			('intendedDelivery', 'IntendedDelivery', False, True),
			('handlingType', 'HandlingType', False, True)
		])
		return response

	def lift_moved(
		self,
		tag_path,
		error_code=None,
		error_message=None
	):
		values = self._read_values(tag_path, [
			'MissionId',
			'LiftIdentifier',
			'Position',
			'Result'
		])
		return self.client.lift_moved(
			result=values['Result'],
			mission_id=values['MissionId'],
			position=values['Position'],
			error_code=error_code,
			error_message=error_message,
			lift_identifier=values['LiftIdentifier']
		)
		
	def mission_validation(
		self,
		tag_path,
		error_code=None,
		error_message=None
	):
		values = self._read_values(tag_path, [
			'MissionId',
			'LiftIdentifier',
			'Position',
			'Result'
		])
		return self.client.mission_validation(
			result=values['Result'],
			mission_id=values['MissionId'],
			position=values['Position'],
			error_code=error_code,
			error_message=error_message,
			lift_identifier=values['LiftIdentifier']
		)	

	def mission_result(
		self,
		tag_path,
		error_code=None,
		error_message=None
	):
		values = self._read_values(tag_path, [
			'MissionId',
			'LiftIdentifier',
			'Position',
			'Result'
		])
		return self.client.mission_result(
			result=values['Result'],
			mission_id=values['MissionId'],
			position=values['Position'],
			error_code=error_code,
			error_message=error_message,
			lift_identifier=values['LiftIdentifier']
		)

	def lift_load_moved(self, tag_path):
		values = self._read_values(tag_path, [
			'Barcode',
			'LiftIdentifier',
			'Position',
			'Reason'
		])
		return self.client.lift_load_moved(
			barcode=values['Barcode'],
			position=values['Position'],
			reason=values['Reason'],
			lift_identifier=values['LiftIdentifier']
		)

	def position_status(self, tag_path):
		values = self._read_values(tag_path, [
			'Position',
			'CurrentStatus',
			'LiftIdentifier',
			'Barcode',
			'Message'
		])
		response = self.client.position_status(
			position=values['Position'],
			current_status=values['CurrentStatus'],
			barcode=values['Barcode'],
			message=values['Message'],
			lift_identifier=values['LiftIdentifier']
		)
		self._write_response(response, tag_path, [
			('disabled', 'Disabled', False, True),
			('barcode', 'Barcode', False, False)
		])
		return response

	def position_state_changed(self, tag_path):
		values = self._read_values(tag_path, [
			'Position',
			'Direction',
			'Enabled',
			'Message'
		])
		return self.client.position_state_changed(
			position=values['Position'],
			direction=values['Direction'],
			enabled=values['Enabled'],
			message=values['Message']
		)
