import unittest
import system.tag

from movu.movu_lift_client import MovuLiftClient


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
			tag_root='MovuApi'
		)

	def test_api_smoke(self):
		client = self.client
		self.assert_status('lift_moved_result', client.lift_moved_result(body={'result': 'Success'}), 200)
		self.assert_status('mission_result', client.mission_result(body={'result': 'Success'}), 200)
		self.assert_status('mission_validation_result', client.mission_validation_result(body={'result': 'Success'}), 200)
		self.assert_status('lift_health', client.lift_health(), 200)
		self.assert_status('lift_load_moved', client.lift_load_moved(body={'barcode': 'test', 'liftIdentifier': 'test'}), 200)
		self.assert_status('lift_state_change', client.lift_state_change(body={'enabled': True, 'liftIdentifier': 'test'}), 200)
		self.assert_status('lift_status_update', client.lift_status_update(body={'alarmActive': True, 'currentStatus': 'Running', 'eStopPulled': True, 'liftIdentifier': 'test'}), 200)
		self.assert_status('lift_delivery', client.lift_delivery(body={'liftIdentifier': 'test'}), 200)
		self.assert_status('lift_pickup', client.lift_pickup(body={'liftIdentifier': 'test'}), 200)
		self.assert_status('position_state_changed', client.position_state_changed(body={'direction': 'Inbound', 'enabled': True, 'position': 'test'}), 200)
		self.assert_status('position_status', client.position_status(body={'currentStatus': 'Empty', 'position': 'test'}), 200)


	def test_tag_population_smoke(self):
		client = self.client
		self.assert_status('lift_delivery', client.lift_delivery(body={'liftIdentifier': 'test'}), 200)
		tag_value = system.tag.readBlocking([client._default_tag_path('lift_delivery') + '/missionId'])[0]
		self.assertTrue(
			tag_value.quality.isGood(),
			'Tag was not populated: ' + client._default_tag_path('lift_delivery') + '/missionId'
		)
		self.assert_status('lift_pickup', client.lift_pickup(body={'liftIdentifier': 'test'}), 200)
		tag_value = system.tag.readBlocking([client._default_tag_path('lift_pickup') + '/missionId'])[0]
		self.assertTrue(
			tag_value.quality.isGood(),
			'Tag was not populated: ' + client._default_tag_path('lift_pickup') + '/missionId'
		)
		self.assert_status('position_status', client.position_status(body={'currentStatus': 'Empty', 'position': 'test'}), 200)
		tag_value = system.tag.readBlocking([client._default_tag_path('position_status') + '/disabled'])[0]
		self.assertTrue(
			tag_value.quality.isGood(),
			'Tag was not populated: ' + client._default_tag_path('position_status') + '/disabled'
		)

