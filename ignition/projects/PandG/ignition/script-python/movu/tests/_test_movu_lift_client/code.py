from movu.movu_lift_client import MovuLiftClient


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
	movu_client = MovuLiftClient()
	checkpoint_result = {
		"result": "Success",
		"missionId": 123,
		"liftIdentifier": "LIFT1",
		"position": "P1"
	}
	lift_load_request = {
		"liftIdentifier": "LIFT1",
		"barcode": "LOAD1"
	}
	position_details = {
		"position": "P1",
		"currentStatus": "Occupied",
		"liftIdentifier": "LIFT1"
	}
	_assert_status("health", movu_client.get_health(), 200)
	_assert_status("lift moved", movu_client.report_lift_moved(checkpoint_result), 200)
	_assert_status("mission result", movu_client.report_mission_result(checkpoint_result), 200)
	_assert_status(
		"mission validation",
		movu_client.report_mission_validation(checkpoint_result),
		200
	)
	_assert_status("lift load moved", movu_client.report_lift_load_moved({
		"barcode": "LOAD1",
		"liftIdentifier": "LIFT1",
		"position": "P1"
	}), 200)
	_assert_status("lift state changed", movu_client.report_lift_state_changed({
		"liftIdentifier": "LIFT1",
		"enabled": True
	}), 200)
	_assert_status("lift status update", movu_client.report_lift_status_update({
		"liftIdentifier": "LIFT1",
		"currentStatus": "Running",
		"eStopPulled": False,
		"alarmActive": False
	}), 200)
	_assert_status("lift delivery", movu_client.request_lift_delivery(lift_load_request), 200)
	_assert_status("lift pickup", movu_client.request_lift_pickup(lift_load_request), 200)
	_assert_status("position status", movu_client.get_position_status(position_details), 200)
	_assert_status(
		"position state changed",
		movu_client.report_position_state_changed({
			"position": "P1",
			"direction": "Inbound",
			"enabled": True
		}),
		200
	)

	print("All 11 Mockoon endpoint checks passed.")


if __name__ == "__main__":
	main()