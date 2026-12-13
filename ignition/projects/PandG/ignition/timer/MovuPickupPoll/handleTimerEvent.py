"""Ignition timer entry point for automatic Movu pickup polling."""


def handleTimerEvent():
	"""Schedule an automatic pickup request when all gates pass."""
	movu.event_runtime.pickup_poll_due(None)
