import system.net
import system.util

class MovuLiftClient:
	def __init__(self, base_url="http://localhost:3006"):
		self.url = base_url.rstrip("/")
		self.client = system.net.httpClient(timeout=10000)
		self.headers = {"Content-Type": "application/json"}

	def _url(self, path):
		return "{url}/movu-api/lift/v1/{path}".format(url=self.url, path=path)

	def _get(self, path):
		return self.client.get(self._url(path), headers=self.headers)

	def _post(self, path, body):
		return self.client.post(
			self._url(path),
			data=system.util.jsonEncode(body),
			headers=self.headers
		)

	def get_health(self):
		return self._get("health")

	def report_lift_moved(self, result):
		return self._post("lift-moved", result)

	def report_mission_result(self, result):
		return self._post("mission-result", result)

	def report_mission_validation(self, result):
		return self._post("mission-validation", result)

	def report_lift_load_moved(self, request):
		return self._post("lift-load-moved", request)

	def report_lift_state_changed(self, details):
		return self._post("lift-state-changed", details)

	def report_lift_status_update(self, details):
		return self._post("lift-status-update", details)

	def request_lift_delivery(self, request):
		return self._post("lift-delivery", request)

	def request_lift_pickup(self, request):
		return self._post("lift-pickup", request)

	def report_position_state_changed(self, details):
		return self._post("position-state-changed", details)

	def get_position_status(self, request):
		return self._post("position-status", request)
