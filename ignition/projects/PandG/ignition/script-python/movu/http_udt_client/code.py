import urllib

import system.net
import system.tag
import system.util

class Response:
	def __init__(self, data, status_code):
		self.data = data
		self.status_code = status_code
	
	def getStatusCode(self):
		return self.status_code
		
	def __str__(self):
		return "status_code: {status_code}\ndata: {data}\n".format(status_code=self.status_code,data=self.data)

class HttpUDTClient(object):
	def __init__(self, base_url="http://localhost", tag_provider='default', tag_root='MovuApi'):
		self.url = base_url.rstrip("/")
		self.tag_provider = tag_provider or "default"
		self.tag_root = tag_root.strip("/ ")
		self.client = system.net.httpClient(timeout=10000)
		self.headers = {"Content-Type": "application/json", "Accept": "application/json"}

	def _url(self, path):
		return self.url.rstrip("/") + "/" + path.lstrip("/")

	def _decode_response(self, response):
		status_code = response.getStatusCode()
		text = getattr(response, "text", "")
		if text is None:
			return Response(
				None,
				status_code
			)
		text = str(text).strip()
		if not text:
			return Response(
				None,
				status_code
			)
		try:
			return Response(
				system.util.jsonDecode(text),
				status_code
			)
		except Exception:
			return Response(
				None,
				status_code
			)


	def _request(self, method, path, body=None, query=None):
		full_path = self._url(path)
		if query:
			full_path = full_path + "?" + urllib.urlencode(query)
		method = method.upper()
		if method == "GET":
			response = self.client.get(full_path, headers=self.headers)
		elif method == "POST":
			response = self.client.post(full_path, data=system.util.jsonEncode(body), headers=self.headers)
		elif method == "PUT":
			response = self.client.put(full_path, data=system.util.jsonEncode(body), headers=self.headers)
		elif method == "DELETE":
			response = self.client.delete(full_path, headers=self.headers)
		else:
			response = self.client.request(method, full_path, data=system.util.jsonEncode(body), headers=self.headers)
		return self._decode_response(response)

