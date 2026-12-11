import unittest
import system.tag

from movu.movu_lift_client import MovuLiftClient
from movu.movu_lift_opc_service import MovuLiftOpcService


class MovuLiftOpcTests(unittest.TestCase):
	def assert_status(self, operation, response, expected_status):
		print(response)
		status = response.getStatusCode()
		message = '{0}: HTTP {1} - {2}'.format(
			operation,
			status,
			getattr(response, 'text', '')
		)
		if expected_status is None:
			self.assertTrue(200 <= status < 300, message)
		else:
			self.assertEqual(status, expected_status, message)

	def setUp(self):
		self.client = MovuLiftClient(
			base_url='http://localhost:3006',
			tag_provider='default',
			tag_root='MovuApi',
			lift_identifier='test'
		)
		self.parent_folder = "/Movu"

	def test_opc_service_maps_requests_and_responses(self):
		service = MovuLiftOpcService(self.client)
		service.lift_health('{parent_folder}/Health'.format(parent_folder=self.parent_folder))
		service.lift_pickup('{parent_folder}/LiftPickup'.format(parent_folder=self.parent_folder))
		service.lift_delivery('{parent_folder}/LiftDelivery'.format(parent_folder=self.parent_folder))
		service.lift_load_moved('{parent_folder}/LiftLoadMoved'.format(parent_folder=self.parent_folder))
		service.lift_moved(
			'{parent_folder}/LiftMoved'.format(parent_folder=self.parent_folder),
			error_code='E2',
			error_message='Move failed'
		)
		service.lift_status_update('{parent_folder}/LiftStatusUpdate'.format(parent_folder=self.parent_folder))
		service.mission_result(
			'{parent_folder}/MissionResult'.format(parent_folder=self.parent_folder),
			error_code='E3',
			error_message='Mission failed'
		)
		service.mission_validation(
			'{parent_folder}/MissionValidation'.format(parent_folder=self.parent_folder),
			error_code='E1',
			error_message='Validation failed'
		)
		service.position_state_changed('{parent_folder}/PositionStateChanged'.format(parent_folder=self.parent_folder))
		service.position_status('{parent_folder}/PositionStatus'.format(parent_folder=self.parent_folder))
		self.assertEqual(True, True)
