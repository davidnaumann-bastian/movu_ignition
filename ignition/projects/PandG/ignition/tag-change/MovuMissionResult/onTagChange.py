def onTagChange(initialChange, newValue, previousValue, event, executionCount):
	if newValue.value and (initialChange or not previousValue.value):
		movu.event_runtime.raise_request(
			'MissionResult',
			'mission-result',
			1
		)
