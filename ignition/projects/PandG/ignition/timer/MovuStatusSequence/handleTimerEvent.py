"""Ignition timer entry point for Movu status requests."""


def handleTimerEvent():
	"""Schedule a lift status request when its slot is idle."""
	movu.event_runtime.status_due(None)
