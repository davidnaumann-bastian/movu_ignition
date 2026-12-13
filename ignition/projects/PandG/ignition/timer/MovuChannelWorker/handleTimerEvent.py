"""Ignition timer entry point for the Movu channel worker."""


def handleTimerEvent():
	"""Process one eligible Movu worker request."""
	movu.worker.run()
