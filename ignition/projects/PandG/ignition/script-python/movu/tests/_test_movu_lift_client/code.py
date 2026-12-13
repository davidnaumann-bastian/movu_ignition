"""Unit tests for Movu lift API request mapping."""

import unittest

from movu.movu_lift_client import MovuLiftClient


class MovuLiftClientUnitTests(unittest.TestCase):
	"""Verify that client methods construct the expected HTTP payloads."""

	def setUp(self):
		"""Create a client configured for isolated request capture."""
		self.client = MovuLiftClient(
			base_url='http://unit-test.invalid',
			tag_provider='default',
			tag_root='Movu',
			lift_identifier='test'
		)

	def test_request_bodies_are_fully_mapped(self):
		"""Verify all public route helpers map arguments into API bodies."""
		requests = []

		def capture_request(method, path, body=None, query=None):
			"""Capture a request and return its body to the caller."""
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
			'result': 'Success'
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
			'barcode': ''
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
			'barcode': 'barcode4'
		})
