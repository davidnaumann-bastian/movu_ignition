import unittest

from movu.movu_lift_client import MovuLiftClient


class MovuLiftClientTests(unittest.TestCase):
	def setUp(self):
		self.movu_client = MovuLiftClient()
		self.checkpoint_result = {
			"result": "Success",
			"missionId": 123,
			"liftIdentifier": "LIFT1",
			"position": "P1"
		}
		self.lift_load_request = {
			"liftIdentifier": "LIFT1",
			"barcode": "LOAD1"
		}
		self.position_details = {
			"position": "P1",
			"currentStatus": "Occupied",
			"liftIdentifier": "LIFT1"
		}

	def assert_status(self, endpoint, response, expected_status):
		status_code = response.getStatusCode()
		self.assertEqual(
			status_code,
			expected_status,
			"{0}: HTTP {1}, expected {2} - {3}".format(
				endpoint,
				status_code,
				expected_status,
				response.text
			)
		)

	def test_health(self):
		self.assert_status("health", self.movu_client.get_health(), 200)

	def test_lift_moved(self):
		self.assert_status(
			"lift moved",
			self.movu_client.report_lift_moved(self.checkpoint_result),
			200
		)

	def test_mission_result(self):
		self.assert_status(
			"mission result",
			self.movu_client.report_mission_result(self.checkpoint_result),
			200
		)

	def test_mission_validation(self):
		self.assert_status(
			"mission validation",
			self.movu_client.report_mission_validation(self.checkpoint_result),
			200
		)

	def test_lift_load_moved(self):
		self.assert_status(
			"lift load moved",
			self.movu_client.report_lift_load_moved({
				"barcode": "LOAD1",
				"liftIdentifier": "LIFT1",
				"position": "P1"
			}),
			200
		)

	def test_lift_state_changed(self):
		self.assert_status(
			"lift state changed",
			self.movu_client.report_lift_state_changed({
				"liftIdentifier": "LIFT1",
				"enabled": True
			}),
			200
		)

	def test_lift_status_update(self):
		self.assert_status(
			"lift status update",
			self.movu_client.report_lift_status_update({
				"liftIdentifier": "LIFT1",
				"currentStatus": "Running",
				"eStopPulled": False,
				"alarmActive": False
			}),
			200
		)

	def test_lift_delivery(self):
		self.assert_status(
			"lift delivery",
			self.movu_client.request_lift_delivery(self.lift_load_request),
			200
		)

	def test_lift_pickup(self):
		self.assert_status(
			"lift pickup",
			self.movu_client.request_lift_pickup(self.lift_load_request),
			200
		)

	def test_position_status(self):
		self.assert_status(
			"position status",
			self.movu_client.get_position_status(self.position_details),
			200
		)

	def test_position_state_changed(self):
		self.assert_status(
			"position state changed",
			self.movu_client.report_position_state_changed({
				"position": "P1",
				"direction": "Inbound",
				"enabled": True
			}),
			200
		)