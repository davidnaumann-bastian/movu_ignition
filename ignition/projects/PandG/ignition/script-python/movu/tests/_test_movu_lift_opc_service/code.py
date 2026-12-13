import unittest

from movu.movu_lift_opc_service import MovuLiftOpcService


class Response:
	def __init__(self, status_code, data):
		self.status_code = status_code
		self.data = data

	def getStatusCode(self):
		return self.status_code


class FakeLiftClient:
	tag_provider = 'default'
	lift_identifier = 'WH1INBLFT001'

	def __init__(self):
		self.calls = []
		self.responses = []

	def _call(self, route, **kwargs):
		self.calls.append((route, kwargs))
		if self.responses:
			return self.responses.pop(0)
		return Response(400, None)

	def lift_status_update(self, **kwargs):
		return self._call('lift-status-update', **kwargs)

	def lift_health(self):
		return self._call('health')

	def lift_pickup(self, **kwargs):
		return self._call('lift-pickup', **kwargs)

	def lift_delivery(self, **kwargs):
		return self._call('lift-delivery', **kwargs)

	def mission_validation(self, **kwargs):
		return self._call('mission-validation', **kwargs)

	def lift_moved(self, **kwargs):
		return self._call('lift-moved', **kwargs)

	def mission_result(self, **kwargs):
		return self._call('mission-result', **kwargs)

	def lift_load_moved(self, **kwargs):
		return self._call('lift-load-moved', **kwargs)

	def position_status(self, **kwargs):
		return self._call('position-status', **kwargs)

	def position_state_changed(self, **kwargs):
		return self._call('position-state-changed', **kwargs)


class FakeOpcService(MovuLiftOpcService):
	def __init__(self, client, values):
		MovuLiftOpcService.__init__(
			self,
			client,
			area='Inbound',
			channel='Channel1'
		)
		self.values = values
		self.writes = []

	def _read_paths(self, paths):
		return dict((path, self.values[path]) for path in paths)

	def _write_paths(self, paths, values):
		self.writes.extend(zip(paths, values))


class MovuLiftOpcUnitTests(unittest.TestCase):
	def setUp(self):
		self.client = FakeLiftClient()
		self.values = {
			'[default]Movu/Inbound/LiftIN/LoadBarcode': 'PALLET-1',
			'[default]Movu/Inbound/LiftIN/LiftStatus': 2,
			'[default]Movu/Inbound/LiftIN/EStopPulled': False,
			'[default]Movu/Inbound/LiftIN/AlarmActive': False,
			'[default]Movu/Inbound/LiftIN/MovedToPosition_Failure': True,
			'[default]Movu/Inbound/LiftIN/MovedToPosition_Error': '9053: stalled',
			'[default]Movu/Inbound/LiftIN/LoadReceived_Failure': True,
			'[default]Movu/Inbound/LiftIN/LoadReceived_Error': '9053: not received',
			'[default]Movu/Inbound/LiftIN/LoadSent_Failure': False,
			'[default]Movu/Inbound/LiftIN/LoadSent_Error': '',
			'[default]Movu/Inbound/LiftIN/MissionDone_Failure': False,
			'[default]Movu/Inbound/LiftIN/MissionDone_Error': '',
			'[default]Movu/Inbound/Mission/MissionId': '1600000000000001',
			'[default]Movu/Inbound/Mission/Destination': 'WH1INBLPD001003006',
			'[default]Movu/Inbound/LiftIN/Pos2/PositionStatus': 2,
			'[default]Movu/Inbound/LiftIN/Pos2/Barcode': 'PALLET-1',
			'[default]Movu/Inbound/LiftIN/Pos2/PosDir/HMI_Disable': False,
			'[default]Movu/Inbound/LiftIN/Pos2/PosDir/CNV_Disable': True,
			'[default]Movu/Inbound/LiftIN/Pos2/PosDir/AOR_Disable': False
		}
		self.service = FakeOpcService(self.client, self.values)

	def test_plc_inputs_are_used_to_build_requests(self):
		self.service.lift_status_update()
		self.service.lift_delivery()
		self.service.lift_moved()
		self.service.mission_result()
		self.service.position_state_changed(
			'WH1INBLPD001003006',
			2,
			'Outbound'
		)

		self.assertEqual(self.client.calls[0][1], {
			'alarm_active': False,
			'current_status': 'Running',
			'e_stop_pulled': False,
			'lift_identifier': 'WH1INBLFT001'
		})
		self.assertEqual(
			self.client.calls[1][1]['barcode'],
			'PALLET-1'
		)
		self.assertEqual(
			self.client.calls[2][1]['error_message'],
			'9053: stalled'
		)
		self.assertEqual(
			self.client.calls[3][1]['error_message'],
			'9053: not received'
		)
		self.assertFalse(self.client.calls[4][1]['enabled'])

	def test_pickup_mission_is_stored_as_internal_state(self):
		self.client.responses.append(Response(200, {
			'missionId': 1600000000000001,
			'destination': 'WH1INBLPD001003006',
			'intendedDelivery': 'delivery-1',
			'handlingType': 'Pallet'
		}))

		self.service.lift_pickup()

		writes = dict(self.service.writes)
		self.assertEqual(
			writes['[default]Movu/Inbound/Mission/MissionId'],
			'1600000000000001'
		)
		self.assertEqual(
			writes['[default]Movu/Inbound/Mission/HandlingType'],
			1
		)
		self.assertFalse(
			'[default]Movu/Inbound/LiftOUT/MissionReady' in writes
		)

	def test_health_and_position_replies_only_write_output_members(self):
		self.client.responses.extend([
			Response(200, {
				'apiStatus': 'Healthy',
				'healthChecks': []
			}),
			Response(200, {
				'disabled': True,
				'barcode': 'SERVICE-BARCODE'
			})
		])

		self.service.lift_health()
		self.service.position_status('WH1INBLPD001003006', 2)

		writes = dict(self.service.writes)
		self.assertTrue(
			writes['[default]Movu/Channel1/State/ServiceHealthy']
		)
		self.assertTrue(
			writes['[default]Movu/Inbound/LiftOUT/ServiceHealthy']
		)
		self.assertTrue(
			writes['[default]Movu/Inbound/LiftOUT/Pos_Disabled2']
		)
		self.assertEqual(
			writes['[default]Movu/Inbound/Pos/2/ReplyBarcode'],
			'SERVICE-BARCODE'
		)

	def test_packed_position_disable_preserves_other_bits(self):
		self.values[
			'[default]Movu/Inbound/LiftOUT/Pos_Disabled'
		] = 0b001
		self.service.packed_position_outputs = True
		self.client.responses.append(Response(200, {
			'disabled': True,
			'barcode': 'PALLET-1'
		}))

		self.service.position_status('WH1INBLPD001003006', 2)

		writes = dict(self.service.writes)
		self.assertEqual(
			writes['[default]Movu/Inbound/LiftOUT/Pos_Disabled'],
			0b101
		)
