import unittest

import movu.tests._test_movu_lift_client as lift_client_tests
import movu.tests._test_movu_lift_opc_service as lift_opc_tests


def main():
	test_loader = unittest.TestLoader()
	test_suite = test_loader.loadTestsFromModule(lift_client_tests)
	test_suite.addTests(test_loader.loadTestsFromModule(lift_opc_tests))
	test_result = unittest.TextTestRunner(verbosity=2).run(test_suite)
	if not test_result.wasSuccessful():
		raise AssertionError('Generated HTTP client tests failed')
	return test_result
