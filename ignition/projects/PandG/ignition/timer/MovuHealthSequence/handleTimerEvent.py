"""Ignition timer entry point for Movu health requests."""


def handleTimerEvent():
	"""Schedule a health request when the service permits one."""
	movu.event_runtime.health_due(None)
