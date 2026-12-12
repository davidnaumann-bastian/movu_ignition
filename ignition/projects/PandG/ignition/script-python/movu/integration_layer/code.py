class IntegrationLayer:
	def __init__(self, opc_client):
		self.opc_client = opc_client

	def lift_pickup(self):
		return self.opc_client.lift_pickup()

	def lift_moved(self):
		return self.opc_client.lift_moved()

	def mission_result(self):
		return self.opc_client.mission_result()
