import unittest


def main():
	test_modules = (
		movu.tests._test_movu_lift_client,
		movu.tests._test_movu_equipment_client
	)
	test_loader = unittest.TestLoader()
	test_suite = unittest.TestSuite()
	for test_module in test_modules:
		test_suite.addTests(test_loader.loadTestsFromModule(test_module))

	test_result = unittest.TextTestRunner(verbosity=2).run(test_suite)
	if not test_result.wasSuccessful():
		raise AssertionError("Movu unittest suite failed")
	return test_result
