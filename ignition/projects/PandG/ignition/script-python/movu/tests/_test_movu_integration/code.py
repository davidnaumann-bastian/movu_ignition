"""Integration tests for the Movu HTTP and PLC-facing services."""

import unittest

import system.tag

from movu.movu_lift_client import MovuLiftClient
from movu.movu_lift_opc_service import MovuLiftOpcService


class MovuMockoonIntegrationTests(unittest.TestCase):
	"""Exercise Movu operations against the local Mockoon service."""

	def setUp(self):
		"""Configure the client and initialize PLC input tags."""
		self.client = MovuLiftClient(
			base_url='http://localhost:3006',
			lift_identifier='WH1INBLFT001'
		)
		self.service = MovuLiftOpcService(
			self.client,
			area='Inbound',
			channel='Channel1',
			tag_root='Movu',
			plc_tag_root='Movu',
			packed_position_outputs=False
		)
		self.lift_in = '[default]Movu/Inbound/LiftIN'
		self._write([
			self.lift_in + '/LiftStatus',
			self.lift_in + '/EStopPulled',
			self.lift_in + '/AlarmActive',
			self.lift_in + '/LoadBarcode',
			self.lift_in + '/MovedToPosition_Failure',
			self.lift_in + '/MovedToPosition_Error',
			self.lift_in + '/LoadReceived_Failure',
			self.lift_in + '/LoadReceived_Error',
			self.lift_in + '/LoadSent_Failure',
			self.lift_in + '/LoadSent_Error',
			self.lift_in + '/MissionDone_Failure',
			self.lift_in + '/MissionDone_Error',
			self.lift_in + '/Pos2/PositionStatus',
			self.lift_in + '/Pos2/Barcode',
			self.lift_in + '/Pos2/PosDir/HMI_Disable',
			self.lift_in + '/Pos2/PosDir/CNV_Disable',
			self.lift_in + '/Pos2/PosDir/AOR_Disable'
		], [
			2,
			False,
			False,
			'PALLET-1',
			False,
			'',
			False,
			'',
			False,
			'',
			False,
			'',
			2,
			'PALLET-1',
			False,
			False,
			False
		])

	def _write(self, paths, values):
		"""Write integration-test tags and assert every write is healthy."""
		qualities = system.tag.writeBlocking(paths, values)
		bad_paths = [
			path
			for path, quality in zip(paths, qualities)
			if not quality.isGood()
		]
		self.assertEqual([], bad_paths)

	def _assert_success(self, response):
		"""Assert that an HTTP response has a successful status."""
		self.assertTrue(
			200 <= response.getStatusCode() < 300,
			'HTTP {0}: {1}'.format(
				response.getStatusCode(),
				getattr(response, 'text', '')
			)
		)

	def test_gateway_to_mockoon_happy_path(self):
		"""Verify the end-to-end gateway-to-Mockoon happy path."""
		self._assert_success(self.service.lift_health())
		self._assert_success(self.service.lift_status_update())
		self._assert_success(self.service.lift_pickup())
		self._assert_success(self.service.mission_validation())
		self._assert_success(self.service.lift_moved())
		self._assert_success(self.service.mission_result())
		self._assert_success(self.service.lift_delivery())
		self._assert_success(
			self.service.position_status('WH1INBLPD001003006', 2)
		)
		self._assert_success(
			self.service.position_state_changed(
				'WH1INBLPD001003006',
				2,
				1
			)
		)

		paths = [
			'[default]Movu/Channel1/State/ServiceHealthy',
			'[default]Movu/Inbound/LiftOUT/ServiceHealthy',
			'[default]Movu/Inbound/Mission/MissionId',
			'[default]Movu/Inbound/Mission/Destination',
			'[default]Movu/Inbound/Mission/HandlingType',
			'[default]Movu/Inbound/LiftOUT/Pos_Disabled2',
			'[default]Movu/Inbound/Pos/2/ReplyBarcode'
		]
		values = [
			item.value
			for item in system.tag.readBlocking(paths)
		]
		self.assertTrue(values[0])
		self.assertTrue(values[1])
		self.assertEqual('1600000000000001', values[2])
		self.assertEqual('WH1INBLPD001003006', values[3])
		self.assertEqual(1, values[4])
		self.assertFalse(values[5])
		self.assertEqual('PALLET-1', values[6])

	def test_http_routes_are_reachable(self):
		"""Verify each configured Movu lift route accepts a request."""
		self._assert_success(
			self.client.lift_moved(
				result='Success',
				mission_id=1,
				position='WH1INBLPD001003006'
			)
		)
		self._assert_success(
			self.client.mission_result(
				result='Success',
				mission_id=1,
				position='WH1INBLPD001003006'
			)
		)
		self._assert_success(self.client.mission_validation())
		self._assert_success(self.client.lift_health())
		self._assert_success(
			self.client.lift_load_moved(
				barcode='PALLET-1',
				position='WH1INBLPD001003006',
				reason='ManualMove'
			)
		)
		self._assert_success(self.client.lift_state_change(enabled=True))
		self._assert_success(
			self.client.lift_status_update(
				alarm_active=False,
				current_status='Running',
				e_stop_pulled=False
			)
		)
		self._assert_success(self.client.lift_delivery(barcode='PALLET-1'))
		self._assert_success(self.client.lift_pickup())
		self._assert_success(
			self.client.position_state_changed(
				position='WH1INBLPD001003006',
				direction='Inbound',
				enabled=True
			)
		)
		self._assert_success(
			self.client.position_status(
				position='WH1INBLPD001003006',
				current_status='Empty',
				barcode=''
			)
		)


class MovuLivePlcIntegrationTests(unittest.TestCase):
	"""Verify connectivity to tags supplied by the real PLC."""

	def test_pallet_track_is_readable_from_real_controller(self):
		"""Verify core pallet-tracking tags can be read with good quality."""
		paths = [
			'[default]MovuOpc/Inbound/PalletTrack/Movu/OwnerPlc',
			'[default]MovuOpc/Inbound/PalletTrack/Movu/XferSeq',
			'[default]MovuOpc/Inbound/PalletTrack/Movu/LastSentBarcode'
		]
		values = system.tag.readBlocking(paths)
		bad_paths = [
			path
			for path, value in zip(paths, values)
			if not value.quality.isGood()
		]
		self.assertEqual([], bad_paths)
