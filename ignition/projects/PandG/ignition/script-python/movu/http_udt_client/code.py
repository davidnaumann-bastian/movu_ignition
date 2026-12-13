"""Shared HTTP transport for Movu Ignition integrations."""

try:
	from urllib import urlencode
except ImportError:
	from urllib.parse import urlencode

import system.net
import system.util

try:
	string_types = (basestring,)
except NameError:
	string_types = (str, bytes)


class Response:
	"""Normalized response returned by :class:`HttpUDTClient`."""

	def __init__(self, data, status_code, text='', decode_error=None):
		"""Store decoded response data and its original HTTP representation."""
		self.data = data
		self.status_code = status_code
		self.text = text
		self.decode_error = decode_error

	def getStatusCode(self):
		"""Return the HTTP status code."""
		return self.status_code

	def __str__(self):
		"""Return a human-readable status and data summary."""
		return 'status_code: {0}\ndata: {1}\n'.format(
			self.status_code,
			self.data
		)


class HttpUDTClient(object):
	"""Small HTTP transport shared by the Movu route clients."""

	def __init__(
		self,
		base_url='http://localhost',
		tag_provider='default',
		tag_root='MovuApi',
		timeout=10000,
		http_client=None
	):
		"""Configure a client for an HTTP service exposed to Ignition."""
		self.url = base_url.rstrip('/')
		# Keep these attributes for compatibility with existing OPC setup code.
		self.tag_provider = tag_provider or 'default'
		self.tag_root = tag_root.strip('/ ')
		self.client = http_client or system.net.httpClient(
			timeout=timeout,
			redirect_policy='NEVER'
		)
		self.headers = {
			'Content-Type': 'application/json',
			'Accept': 'application/json'
		}

	def _url(self, path):
		"""Build an absolute URL from a relative API path."""
		return self.url + '/' + path.lstrip('/')

	def _decode_response(self, response):
		"""Decode an Ignition HTTP response as JSON when possible."""
		status_code = response.getStatusCode()
		text = getattr(response, 'text', '')
		if text is None:
			text = ''
		text = str(text)
		if not text.strip():
			return Response(None, status_code, text)
		try:
			return Response(
				system.util.jsonDecode(text),
				status_code,
				text
			)
		except Exception as error:
			return Response(None, status_code, text, error)

	def _encode_body(self, body):
		"""Encode a request body while preserving pre-encoded strings."""
		if body is None:
			return None
		if isinstance(body, string_types):
			return body
		return system.util.jsonEncode(body)

	def request(self, method, path, body=None, query=None):
		"""Execute an HTTP request and return a normalized response."""
		full_path = self._url(path)
		if query:
			full_path += '?' + urlencode(query)
		method = method.upper()
		encoded_body = self._encode_body(body)
		if method == 'GET':
			response = self.client.get(full_path, headers=self.headers)
		elif method == 'POST':
			response = self.client.post(
				full_path,
				data=encoded_body,
				headers=self.headers
			)
		elif method == 'PUT':
			response = self.client.put(
				full_path,
				data=encoded_body,
				headers=self.headers
			)
		elif method == 'DELETE':
			response = self.client.delete(full_path, headers=self.headers)
		else:
			raise ValueError('Unsupported HTTP method: ' + method)
		return self._decode_response(response)

	def _request(self, method, path, body=None, query=None):
		"""Preserve the legacy request entry point used by route clients."""
		return self.request(method, path, body, query)
