import system.tag


class MovuLiftOpcService(object):
	"""Maps the PLC-facing Movu tag model to the HTTP lift client."""

	STATUS_NAMES = {
		1: 'Stopped',
		2: 'Running',
		3: 'Faulted'
	}
	POSITION_STATUS_NAMES = {
		1: 'Empty',
		2: 'Occupied',
		3: 'Faulted',
		4: 'Mismatch'
	}
	DIRECTION_NAMES = {
		1: 'Inbound',
		2: 'Outbound'
	}
	REFUSAL_REASONS = {
		'Fault': 1,
		'Hold': 2
	}
	HANDLING_TYPES = {
		'Pallet': 1,
		'Shuttle': 2,
		'LoadedShuttle': 3
	}

	def __init__(
		self,
		client,
		area='default',
		channel='default',
		lift_identifier=None,
		tag_provider='default',
		tag_root='Movu',
		plc_tag_root=None,
		packed_position_outputs=None
	):
		self.client = client
		self.area = area
		self.channel = channel
		self.lift_identifier = (
			lift_identifier
			if lift_identifier is not None
			else client.lift_identifier
		)
		self.tag_provider = tag_provider or client.tag_provider
		self.tag_root = tag_root.strip('/ ')
		self.plc_tag_root = (
			plc_tag_root.strip('/ ')
			if plc_tag_root is not None
			else self.tag_root
		)
		self.packed_position_outputs = (
			packed_position_outputs
			if packed_position_outputs is not None
			else self.plc_tag_root != self.tag_root
		)

	def _path(self, path, tag_root=None):
		return '[{0}]{1}/{2}'.format(
			self.tag_provider,
			tag_root or self.tag_root,
			path.strip('/ ')
		)

	def _area_path(self, member_path=''):
		return self._path(
			'{0}{1}'.format(
				self.area,
				'/' + member_path if member_path else ''
			)
		)

	def _channel_path(self, member_path=''):
		return self._path(
			'{0}{1}'.format(
				self.channel,
				'/' + member_path if member_path else ''
			)
		)

	def _plc_area_path(self, member_path=''):
		return self._path(
			'{0}{1}'.format(
				self.area,
				'/' + member_path if member_path else ''
			),
			self.plc_tag_root
		)

	def _read_paths(self, paths):
		qualified_values = system.tag.readBlocking(paths)
		bad_paths = []
		values = {}
		for path, qualified_value in zip(paths, qualified_values):
			if not qualified_value.quality.isGood():
				bad_paths.append(path)
			values[path] = qualified_value.value
		if bad_paths:
			raise IOError('Unable to read Movu OPC tags: ' + ', '.join(bad_paths))
		return values

	def _write_paths(self, paths, values):
		qualities = system.tag.writeBlocking(paths, values)
		bad_paths = []
		for path, quality in zip(paths, qualities):
			if not quality.isGood():
				bad_paths.append(path)
		if bad_paths:
			raise IOError('Unable to write Movu OPC tags: ' + ', '.join(bad_paths))

	def _read_members(self, base_path, members):
		paths = [
			base_path.rstrip('/ ') + '/' + member
			for member in members
		]
		by_path = self._read_paths(paths)
		return dict(
			(member, by_path[path])
			for member, path in zip(members, paths)
		)

	def _write_members(self, base_path, members, values):
		paths = [
			base_path.rstrip('/ ') + '/' + member
			for member in members
		]
		self._write_paths(paths, [values[member] for member in members])

	def _position_input_name(self, position_index):
		return 'Pos{0}'.format(position_index)

	def _position_disabled_name(self, position_index, source):
		if source in ('lift', 'zone'):
			return 'Pos_Disabled{0}'.format(position_index)
		return 'Disabled{0}'.format(position_index)

	def _packed_position_member(self, source):
		if source in ('lift', 'zone'):
			return 'Pos_Disabled'
		return 'Disabled'

	def _write_position_disabled(self, output_root, source, position_index, value):
		if not self.packed_position_outputs:
			member = self._position_disabled_name(position_index, source)
			self._write_members(
				output_root,
				[member],
				{member: value}
			)
			return
		member = self._packed_position_member(source)
		packed = self._read_members(output_root, [member])[member]
		mask = 1 << position_index
		updated = packed | mask if value else packed & ~mask
		self._write_members(
			output_root,
			[member],
			{member: updated}
		)

	def _is_success(self, response):
		return 200 <= response.getStatusCode() < 300

	def _require_response_data(self, response, members):
		if not self._is_success(response):
			return None
		if not isinstance(response.data, dict):
			raise ValueError('Movu response is not a JSON object')
		missing = [member for member in members if member not in response.data]
		if missing:
			raise ValueError(
				'Movu response is missing required fields: ' +
				', '.join(missing)
			)
		return response.data

	def _write_refusal(self, response):
		if response.getStatusCode() != 422:
			return
		if not isinstance(response.data, dict):
			raise ValueError('Movu 422 response is not a JSON object')
		reason = response.data.get('reason')
		message = response.data.get('message', '')
		if reason not in self.REFUSAL_REASONS:
			raise ValueError('Unsupported Movu refusal reason: ' + str(reason))
		self._write_members(
			self._plc_area_path('LiftOUT'),
			['LastMessage', 'LastReason'],
			{
				'LastMessage': message,
				'LastReason': self.REFUSAL_REASONS[reason]
			}
		)

	def _write_mission(self, response):
		data = self._require_response_data(response, [
			'missionId',
			'destination',
			'intendedDelivery',
			'handlingType'
		])
		if data is None:
			self._write_refusal(response)
			return
		handling_type = self.HANDLING_TYPES.get(data['handlingType'])
		if handling_type is None:
			raise ValueError(
				'Unsupported handlingType: ' + str(data['handlingType'])
			)
		self._write_members(
			self._area_path('Mission'),
			['MissionId', 'Destination', 'IntendedDelivery', 'HandlingType'],
			{
				'MissionId': str(data['missionId']),
				'Destination': data['destination'],
				'IntendedDelivery': data['intendedDelivery'],
				'HandlingType': handling_type
			}
		)

	def _checkpoint_context(self):
		return self._read_members(
			self._area_path('Mission'),
			['MissionId', 'Destination']
		)

	def _checkpoint_error(self, prefix, failure, error):
		if not failure:
			return ('Success', None, None)
		return ('Failure', '9053', error or prefix + ': PLC reported failure')

	def lift_status_update(self):
		values = self._read_members(
			self._plc_area_path('LiftIN'),
			['LiftStatus', 'EStopPulled', 'AlarmActive']
		)
		status = self.STATUS_NAMES.get(values['LiftStatus'])
		if status is None:
			raise ValueError(
				'Unsupported LiftStatus value: ' + str(values['LiftStatus'])
			)
		return self.client.lift_status_update(
			alarm_active=values['AlarmActive'],
			current_status=status,
			e_stop_pulled=values['EStopPulled'],
			lift_identifier=self.lift_identifier
		)

	def lift_health(self):
		response = self.client.lift_health()
		healthy = self._is_success(response)
		self._write_members(
			self._channel_path('State'),
			['ServiceHealthy'],
			{'ServiceHealthy': healthy}
		)
		self._write_members(
			self._plc_area_path('LiftOUT'),
			['ServiceHealthy'],
			{'ServiceHealthy': healthy}
		)
		return response

	def lift_pickup(self):
		response = self.client.lift_pickup(
			barcode='',
			lift_identifier=self.lift_identifier
		)
		self._write_mission(response)
		if self._is_success(response):
			self._write_members(
				self._area_path('Mission'),
				['Owner'],
				{'Owner': 1}
			)
		return response

	def lift_delivery(self):
		lift_in = self._read_members(
			self._plc_area_path('LiftIN'),
			['LoadBarcode']
		)
		if not lift_in['LoadBarcode']:
			raise ValueError('LiftIN/LoadBarcode is empty')
		response = self.client.lift_delivery(
			barcode=lift_in['LoadBarcode'],
			lift_identifier=self.lift_identifier
		)
		self._write_mission(response)
		if self._is_success(response):
			self._write_members(
				self._area_path('Mission'),
				['Owner'],
				{'Owner': 2}
			)
		return response

	def mission_validation(
		self,
		result='Success',
		error_code=None,
		error_message=None
	):
		mission = self._checkpoint_context()
		return self.client.mission_validation(
			result=result,
			mission_id=int(mission['MissionId']),
			position=mission['Destination'],
			error_code=error_code,
			error_message=error_message,
			lift_identifier=self.lift_identifier
		)

	def lift_moved(
		self,
		error_code=None,
		error_message=None
	):
		lift_in = self._read_members(
			self._plc_area_path('LiftIN'),
			['MovedToPosition_Failure', 'MovedToPosition_Error']
		)
		mission = self._checkpoint_context()
		if error_code is not None or error_message is not None:
			result, code, message = (
				'Failure',
				error_code,
				error_message
			)
		else:
			result, code, message = self._checkpoint_error(
				'MovedToPosition',
				lift_in['MovedToPosition_Failure'],
				lift_in['MovedToPosition_Error']
			)
		return self.client.lift_moved(
			result=result,
			mission_id=int(mission['MissionId']),
			position=mission['Destination'],
			error_code=code,
			error_message=message,
			lift_identifier=self.lift_identifier
		)

	def mission_result(self, error_code=None, error_message=None):
		lift_in = self._read_members(
			self._plc_area_path('LiftIN'),
			[
				'LoadReceived_Failure',
				'LoadReceived_Error',
				'LoadSent_Failure',
				'LoadSent_Error',
				'MissionDone_Failure',
				'MissionDone_Error'
			]
		)
		mission = self._checkpoint_context()
		failures = [
			(
				lift_in['LoadReceived_Failure'],
				'LoadReceived',
				lift_in['LoadReceived_Error']
			),
			(
				lift_in['LoadSent_Failure'],
				'LoadSent',
				lift_in['LoadSent_Error']
			),
			(
				lift_in['MissionDone_Failure'],
				'MissionDone',
				lift_in['MissionDone_Error']
			)
		]
		result = 'Success'
		code = None
		message = None
		if error_code is not None or error_message is not None:
			result = 'Failure'
			code = error_code
			message = error_message
		else:
			for failed, prefix, plc_error in failures:
				result, code, message = self._checkpoint_error(
					prefix,
					failed,
					plc_error
				)
				if failed:
					break
		return self.client.mission_result(
			result=result,
			mission_id=int(mission['MissionId']),
			position=mission['Destination'],
			error_code=code,
			error_message=message,
			lift_identifier=self.lift_identifier
		)

	def lift_load_moved(self):
		values = self._read_members(
			self._plc_area_path('LiftIN'),
			[
				'LoadCurrentBarcode',
				'LoadCurrentPosition',
				'LoadMoved_ReasonCode'
			]
		)
		reason = 'ManualMove' if values['LoadMoved_ReasonCode'] == 1 else None
		return self.client.lift_load_moved(
			barcode=values['LoadCurrentBarcode'],
			position=values['LoadCurrentPosition'],
			reason=reason,
			lift_identifier=self.lift_identifier
		)

	def position_status(
		self,
		position,
		position_index,
		source='lift',
		zone=None,
		current_status=None
	):
		if source == 'lift':
			base_path = self._plc_area_path(
				'LiftIN/{0}'.format(
					self._position_input_name(position_index)
				)
			)
		elif source == 'nonlift':
			base_path = self._plc_area_path(
				'NonLiftIN/{0}'.format(
					self._position_input_name(position_index)
				)
			)
		elif source == 'zone':
			if not zone:
				raise ValueError('zone is required for a zone position')
			base_path = self._plc_area_path('Zone/{0}/CNV'.format(zone))
		else:
			raise ValueError('Unsupported position source: ' + str(source))
		plc = self._read_members(
			base_path,
			['PositionStatus', 'Barcode']
		) if source != 'zone' else self._read_members(base_path, ['Barcode'])
		if source == 'zone':
			if not current_status:
				raise ValueError(
					'current_status is required for a zone position'
				)
		else:
			status_value = plc.get('PositionStatus')
			current_status = self.POSITION_STATUS_NAMES.get(status_value)
			if current_status is None:
				raise ValueError(
					'Unsupported PositionStatus value: ' + str(status_value)
				)
		response = self.client.position_status(
			position=position,
			current_status=current_status,
			barcode=plc['Barcode'],
			lift_identifier=(
				self.lift_identifier
				if source in ('lift', 'zone')
				else ''
			)
		)
		data = self._require_response_data(response, ['disabled'])
		if data is not None:
			output = self._plc_area_path(
				'LiftOUT'
				if source in ('lift', 'zone')
				else 'NonLiftOUT'
			)
			self._write_position_disabled(
				output,
				source,
				position_index,
				data['disabled']
			)
			self._write_members(
				self._area_path('Pos/{0}'.format(position_index)),
				['ServiceDisabled', 'ReplyBarcode'],
				{
					'ServiceDisabled': data['disabled'],
					'ReplyBarcode': data.get('barcode', '')
				}
			)
		return response

	def position_state_changed(self, position, position_index, direction):
		pos_dir = self._plc_area_path(
			'LiftIN/{0}/PosDir'.format(
				self._position_input_name(position_index)
			)
		)
		values = self._read_members(
			pos_dir,
			['HMI_Disable', 'CNV_Disable', 'AOR_Disable']
		)
		enabled = not (
			values['HMI_Disable'] or
			values['CNV_Disable'] or
			values['AOR_Disable']
		)
		direction = self.DIRECTION_NAMES.get(direction, direction)
		if direction not in ('Inbound', 'Outbound'):
			raise ValueError('Unsupported position direction: ' + str(direction))
		return self.client.position_state_changed(
			position=position,
			direction=direction,
			enabled=enabled,
			message=''
		)
