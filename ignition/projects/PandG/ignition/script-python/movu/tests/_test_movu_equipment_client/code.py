from movu.movu_equipment_client import MovuEquipmentClient


def _assert_status(endpoint, response, expected_status):
	status_code = response.getStatusCode()
	assert status_code == expected_status, (
		"{0}: HTTP {1}, expected {2} - {3}".format(
			endpoint,
			status_code,
			expected_status,
			response.text
		)
	)
	print("PASS {0}: HTTP {1}".format(endpoint, status_code))


def main():
	movu_client = MovuEquipmentClient()
	requested_load = {
		"externId": "LOAD1",
		"loadType": 1,
		"heightInMm": 1500,
		"weightInG": 800,
		"inventoryAttributes": {
			"inventoryRule": "None",
			"locationRule": "None"
		}
	}
	load_details = {
		"loadType": 1,
		"heightInMm": 1500,
		"weightInG": 800,
		"inventoryAttributes": requested_load["inventoryAttributes"]
	}
	_assert_status("health", movu_client.get_health(), 200)
	_assert_status("load entry selection", movu_client.assign_best_entry(requested_load), 200)
	_assert_status(
		"create or update load",
		movu_client.create_or_update_load("IDNew123", load_details),
		201
	)
	_assert_status("cancel mission", movu_client.cancel_mission("Mission123"), 200)
	_assert_status(
		"cancel mission by external ID",
		movu_client.cancel_mission_by_external_id("IDNew123"),
		200
	)
	_assert_status("create retrieval mission", movu_client.create_retrieval_mission({
		"mission": {"externId": "RetrievalSmokeTest", "priority": 1},
		"retrievalType": "Retrieval",
		"loads": [{"externId": "LOAD1", "sequence": 1}],
		"destinations": ["DROP1"]
	}), 201)
	_assert_status("create store mission", movu_client.create_store_mission({
		"mission": {"externId": "StoreSmokeTest", "priority": 1},
		"requestedLoad": requested_load,
		"sourceId": "DROP1"
	}), 201)
	_assert_status("create transfer mission", movu_client.create_transfer_mission({
		"mission": {"externId": "TransferSmokeTest", "priority": 1},
		"loadExternId": "LOAD1",
		"loadType": 1,
		"loadHeightInMm": 1500,
		"loadWeightInG": 800,
		"sourceId": "SRC1",
		"destinationId": "DST1"
	}), 201)
	_assert_status(
		"get mission by external ID",
		movu_client.get_latest_mission_data("IDVal123"),
		200
	)
	_assert_status("get mission by ID", movu_client.get_mission_data("Mission123"), 200)
	_assert_status("update mission priority", movu_client.update_mission_priority("Mission123"), 200)
	_assert_status("cancel task", movu_client.cancel_task("Task123"), 200)
	_assert_status("get task", movu_client.get_task_data("Task123"), 200)

	print("All 13 equipment endpoint checks passed.")


if __name__ == "__main__":
	main()