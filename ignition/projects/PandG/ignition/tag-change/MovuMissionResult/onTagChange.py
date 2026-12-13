"""Ignition tag-change handler for completed missions."""


def onTagChange(initialChange, newValue, previousValue, event, executionCount):
	"""Raise a mission-result request on initialization or a rising edge."""
	if newValue.value and (initialChange or not previousValue.value):
		movu.event_runtime.raise_request(
			'MissionResult',
			'mission-result',
			1
		)
