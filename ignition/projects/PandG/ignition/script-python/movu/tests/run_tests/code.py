import unittest

import movu.tests._test_movu_lift_client as generated_tests


def main():
	test_loader = unittest.TestLoader()
	test_suite = test_loader.loadTestsFromModule(generated_tests)
	test_result = unittest.TextTestRunner(verbosity=2).run(test_suite)
	if not test_result.wasSuccessful():
		raise AssertionError('Generated HTTP client tests failed')
	return test_result
