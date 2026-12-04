import system.net
import system.util

class MovuEquipmentClient:
	def __init__(self, base_url="http://localhost:3001"):
		self.url = base_url.rstrip("/")
		self.client = system.net.httpClient(timeout=10000)
		self.headers = {"Content-Type": "application/json"}

	def _url(self, path):
		return "{url}/movu-api/equipment/v1/{path}".format(url=self.url, path=path)

	def _get(self, path):
		return self.client.get(self._url(path), headers=self.headers)

	def _post(self, path, body):
		return self.client.post(
			self._url(path),
			data=system.util.jsonEncode(body),
			headers=self.headers
		)

	def _put(self, path, body=None):
		if body is None:
			return self.client.put(self._url(path), headers=self.headers)

		return self.client.put(
			self._url(path),
			data=system.util.jsonEncode(body),
			headers=self.headers
		)

	def get_health(self):
		return self._get("health")

	def assign_best_entry(self, request):
		return self._post("load/entry-selection", request)

	def create_or_update_load(self, external_id, load_details):
		path = "load/{extern_id}".format(extern_id=external_id)
		return self._put(path, load_details)

	def cancel_mission(self, mission_id):
		path = "mission/{mission_id}/cancel".format(mission_id=mission_id)
		return self._put(path)

	def cancel_mission_by_external_id(self, external_id):
		path = "mission/extern/{extern_id}/cancel".format(extern_id=external_id)
		return self._put(path)

	def create_retrieval_mission(self, request):
		return self._post("mission/retrieve", request)

	def create_store_mission(self, request):
		return self._post("mission/store", request)

	def create_transfer_mission(self, request):
		return self._post("mission/transfer", request)

	def get_latest_mission_data(self, external_id):
		path = "mission/extern/{extern_id}".format(extern_id=external_id)
		return self._get(path)

	def get_mission_data(self, mission_id):
		path = "mission/{mission_id}".format(mission_id=mission_id)
		return self._get(path)

	def update_mission_priority(self, mission_id):
		path = "mission/{mission_id}/priority".format(mission_id=mission_id)
		return self._put(path)

	def cancel_task(self, task_id):
		path = "task/{task_id}/cancel".format(task_id=task_id)
		return self._put(path)

	def get_task_data(self, task_id):
		path = "task/{task_id}".format(task_id=task_id)
		return self._get(path)