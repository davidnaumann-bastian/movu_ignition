import unittest

from movu.movu_equipment_client import MovuEquipmentClient


class MovuEquipmentClientTests(unittest.TestCase):
	def setUp(self):
		self.movu_client = MovuEquipmentClient()
		self.requested_load = {
			"externId": "LOAD1",
			"loadType": 1,
			"heightInMm": 1500,
			"weightInG": 800,
			"inventoryAttributes": {
				"inventoryRule": "None",
				"locationRule": "None"
			}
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
		assert True is False

	def test_load_entry_selection(self):
		self.assert_status(
			"load entry selection",
			self.movu_client.assign_best_entry(self.requested_load),
			200
		)

	def test_create_or_update_load(self):
		load_details = {
			"loadType": 1,
			"heightInMm": 1500,
			"weightInG": 800,
			"inventoryAttributes": self.requested_load["inventoryAttributes"]
		}
		self.assert_status(
			"create or update load",
			self.movu_client.create_or_update_load("IDNew123", load_details),
			201
		)

	def test_cancel_mission(self):
		self.assert_status(
			"cancel mission",
			self.movu_client.cancel_mission("Mission123"),
			200
		)

	def test_cancel_mission_by_external_id(self):
		self.assert_status(
			"cancel mission by external ID",
			self.movu_client.cancel_mission_by_external_id("IDNew123"),
			200
		)

	def test_create_retrieval_mission(self):
		self.assert_status(
			"create retrieval mission",
			self.movu_client.create_retrieval_mission({
				"mission": {"externId": "RetrievalSmokeTest", "priority": 1},
				"retrievalType": "Retrieval",
				"loads": [{"externId": "LOAD1", "sequence": 1}],
				"destinations": ["DROP1"]
			}),
			201
		)

	def test_create_store_mission(self):
		self.assert_status(
			"create store mission",
			self.movu_client.create_store_mission({
				"mission": {"externId": "StoreSmokeTest", "priority": 1},
				"requestedLoad": self.requested_load,
				"sourceId": "DROP1"
			}),
			201
		)

	def test_create_transfer_mission(self):
		self.assert_status(
			"create transfer mission",
			self.movu_client.create_transfer_mission({
				"mission": {"externId": "TransferSmokeTest", "priority": 1},
				"loadExternId": "LOAD1",
				"loadType": 1,
				"loadHeightInMm": 1500,
				"loadWeightInG": 800,
				"sourceId": "SRC1",
				"destinationId": "DST1"
			}),
			201
		)

	def test_get_mission_by_external_id(self):
		self.assert_status(
			"get mission by external ID",
			self.movu_client.get_latest_mission_data("IDVal123"),
			200
		)

	def test_get_mission_by_id(self):
		self.assert_status(
			"get mission by ID",
			self.movu_client.get_mission_data("Mission123"),
			200
		)

	def test_update_mission_priority(self):
		self.assert_status(
			"update mission priority",
			self.movu_client.update_mission_priority("Mission123"),
			200
		)

	def test_cancel_task(self):
		self.assert_status(
			"cancel task",
			self.movu_client.cancel_task("Task123"),
			200
		)

	def test_get_task(self):
		self.assert_status(
			"get task",
			self.movu_client.get_task_data("Task123"),
			200
		)
