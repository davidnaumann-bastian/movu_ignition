"""Ignition entry points for running Movu unit and integration tests."""

import unittest

import movu.tests._test_movu_lift_client as lift_client_unit_tests
import movu.tests._test_movu_lift_opc_service as lift_opc_unit_tests
import movu.tests._test_movu_integration as integration_tests


def _run(test_suite, description):
	"""Run a suite and raise an assertion when any test fails."""
	test_result = unittest.TextTestRunner(verbosity=2).run(test_suite)
	if not test_result.wasSuccessful():
		raise AssertionError(description + ' failed')
	return test_result


def _unit_test_suite():
	"""Build the suite containing Movu client and OPC unit tests."""
	test_loader = unittest.TestLoader()
	test_suite = test_loader.loadTestsFromModule(lift_client_unit_tests)
	test_suite.addTests(
		test_loader.loadTestsFromModule(lift_opc_unit_tests)
	)
	return test_suite


def _integration_test_suite():
	"""Build the suite containing Movu integration tests."""
	test_loader = unittest.TestLoader()
	return test_loader.loadTestsFromModule(integration_tests)


def run_unit_tests():
	"""Run all Movu unit tests."""
	return _run(_unit_test_suite(), 'Movu unit tests')


def run_integration_tests():
	"""Run all Movu integration tests."""
	return _run(_integration_test_suite(), 'Movu integration tests')


def run_all_tests():
	"""Run all Movu unit and integration tests as one suite."""
	test_suite = _unit_test_suite()
	test_suite.addTests(_integration_test_suite())
	return _run(test_suite, 'Movu unit and integration tests')


def main():
	"""Run the complete Movu test suite."""
	return run_all_tests()
