import unittest
import system.tag

from movu.movu_lift_client import MovuLiftClient
from movu.movu_lift_opc_service import MovuLiftOpcService


class MovuLiftClientTests(unittest.TestCase):
	def assert_status(self, operation, response, expected_status):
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

	def test_api_smoke(self):
		client = self.client
		self.assert_status('lift_moved', client.lift_moved(result='Success', mission_id=1, position='test'), 200)
		self.assert_status('mission_result', client.mission_result(result='Success', mission_id=1, position='test'), 200)
		self.assert_status('mission_validation', client.mission_validation(), 200)
		self.assert_status('lift_health', client.lift_health(), 200)
		self.assert_status('lift_load_moved', client.lift_load_moved(barcode='111111', position='test', reason='ManualMove'), 200)
		self.assert_status('lift_state_change', client.lift_state_change(enabled=True), 200)
		self.assert_status('lift_status_update', client.lift_status_update(alarm_active=False, current_status='Running', e_stop_pulled=False), 200)
		self.assert_status('lift_delivery', client.lift_delivery(barcode='111111'), 200)
		self.assert_status('lift_pickup', client.lift_pickup(barcode=''), 200)
		self.assert_status('position_state_changed', client.position_state_changed(position='test', direction='Inbound', enabled=True), 200)
		self.assert_status('position_status', client.position_status(position='test', current_status='Empty', barcode=''), 200)

	def test_request_bodies_are_fully_mapped(self):
		requests = []

		def capture_request(method, path, body=None, query=None):
			requests.append((method, path, body, query))
			return body

		self.client._request = capture_request

		self.client.lift_moved(
			result='Failure',
			mission_id=1,
			position='position1',
			error_code='42',
			error_message='Move failed'
		)
		self.client.mission_result(mission_id=2, position='position2')
		self.client.mission_validation(
			result='Failure',
			mission_id=3,
			position='position3',
			error_code='43',
			error_message='Validation failed'
		)
		self.client.lift_load_moved(
			barcode='barcode1',
			position='position4',
			reason='ManualMove'
		)
		self.client.lift_state_change(True, 'Enabled')
		self.client.lift_status_update(
			alarm_active=False,
			current_status='Running',
			e_stop_pulled=False,
			message='Normal'
		)
		self.client.lift_delivery(
			barcode='barcode2',
			lift_identifier='tagged-lift'
		)
		self.client.lift_pickup('barcode3')
		self.client.position_state_changed(
			position='position5',
			direction='Inbound',
			enabled=True,
			message='Drained'
		)
		self.client.position_status(
			position='position6',
			current_status='Occupied',
			barcode='barcode4',
			message='Ready'
		)

		self.assertEqual(requests[0][2], {
			'missionId': 1,
			'liftIdentifier': 'test',
			'position': 'position1',
			'result': 'Failure',
			'errorDetails': [{
				'errorCode': '42',
				'message': 'Move failed'
			}]
		})
		self.assertEqual(requests[1][2], {
			'missionId': 2,
			'liftIdentifier': 'test',
			'position': 'position2',
			'result': 'Success',
			'errorDetails': []
		})
		self.assertEqual(requests[2][2], {
			'missionId': 3,
			'liftIdentifier': 'test',
			'position': 'position3',
			'result': 'Failure',
			'errorDetails': [{
				'errorCode': '43',
				'message': 'Validation failed'
			}]
		})
		self.assertEqual(requests[3][2], {
			'barcode': 'barcode1',
			'liftIdentifier': 'test',
			'position': 'position4',
			'reason': 'ManualMove'
		})
		self.assertEqual(requests[4][2], {
			'liftIdentifier': 'test',
			'enabled': True,
			'message': 'Enabled'
		})
		self.assertEqual(requests[5][2], {
			'liftIdentifier': 'test',
			'alarmActive': False,
			'currentStatus': 'Running',
			'eStopPulled': False,
			'message': 'Normal'
		})
		self.assertEqual(requests[6][2], {
			'liftIdentifier': 'tagged-lift',
			'barcode': 'barcode2'
		})
		self.assertEqual(requests[7][2], {
			'liftIdentifier': 'test',
			'barcode': 'barcode3'
		})
		self.assertEqual(requests[8][2], {
			'position': 'position5',
			'direction': 'Inbound',
			'enabled': True,
			'message': 'Drained'
		})
		self.assertEqual(requests[9][2], {
			'position': 'position6',
			'currentStatus': 'Occupied',
			'liftIdentifier': 'test',
			'barcode': 'barcode4',
			'message': 'Ready'
		})
