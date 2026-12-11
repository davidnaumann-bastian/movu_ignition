import time

class IntegrationLayer:
	def __init__(self, client):
		self.opc_client = opc_client
		self.mission_id = ""
	
	def _on_idle_empty_and_ready_for_pickup():
		self.opc_client.lift_pickup()
	
	def _moved():
		self.opc_client.lift_moved()
	
	def _load_received():
		self.opc_client.mission_result()

""" Examples for later use if needed:
def lift_pickup(self, tag_path):
	values = self._read_values(tag_path, [
		'LiftIdentifier',
		'Barcode'
	])
	status_code = 0
	while status_code != 200:
		try:
			response = self.client.lift_pickup(
				barcode=values['Barcode'],
				lift_identifier=values['LiftIdentifier']
			)
			status_code = response.status_code
		except:
			status_code = 500
		time.sleep(1000)
	self.client.mission_validation(
		result="0",
		mission_id=response["missionId"],
		position=response['destination'],
		error_code="",
		lift_identifier=values['LiftIdentifier']
	)	
	self._write_response(response, tag_path, [
		('missionId', 'MissionId', False, True),
		('destination', 'Destination', False, True),
		('intendedDelivery', 'IntendedDelivery', False, True),
		('handlingType', 'HandlingType', False, True)
	])
	return response
"""