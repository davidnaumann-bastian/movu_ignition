"""Ignition tag-change handler for completed lift movement."""


def onTagChange(initialChange, newValue, previousValue, event, executionCount):
	"""Raise a lift-moved request on initialization or a rising edge."""
	if newValue.value and (initialChange or not previousValue.value):
		movu.event_runtime.raise_request(
			'LiftMoved',
			'lift-moved',
			1
		)
