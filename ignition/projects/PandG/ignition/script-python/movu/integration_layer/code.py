"""Compatibility facade for Movu integration consumers."""


class IntegrationLayer:
	"""Expose the mission operations supported by the configured OPC client."""

	def __init__(self, opc_client):
		"""Store the OPC service used to execute Movu operations."""
		self.opc_client = opc_client

	def lift_pickup(self):
		"""Request and process a lift pickup."""
		return self.opc_client.lift_pickup()

	def lift_moved(self):
		"""Report that the lift has completed its movement."""
		return self.opc_client.lift_moved()

	def mission_result(self):
		"""Report the final mission result."""
		return self.opc_client.mission_result()
