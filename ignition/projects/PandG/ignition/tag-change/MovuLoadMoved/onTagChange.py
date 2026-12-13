"""Ignition tag-change handler for moved loads."""


def onTagChange(initialChange, newValue, previousValue, event, executionCount):
	"""Raise a load-moved request on initialization or a rising edge."""
	if newValue.value and (initialChange or not previousValue.value):
		movu.event_runtime.raise_request(
			'LoadMoved',
			'lift-load-moved',
			1
		)
