"""
Test Runner Script for FoodShare – Food Waste Management System
Discovers and executes all unittest test suites in the tests/ directory.
"""

import os
import sys
import unittest

def run_all_tests():
    """Runs all test cases in tests/ and displays execution summary."""
    tests_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(tests_dir)
    sys.path.insert(0, project_root)

    print("\n" + "=" * 70)
    print("  FoodShare – Software Engineering Lab Automated Test Suite")
    print("  Running Unit & Integration Tests (Python unittest)")
    print("=" * 70 + "\n")

    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=tests_dir, pattern="test_*.py")

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n" + "-" * 70)
    total_tests = result.testsRun
    failed_tests = len(result.failures)
    errored_tests = len(result.errors)
    passed_tests = total_tests - (failed_tests + errored_tests)

    print(f"  Total Tests Executed : {total_tests}")
    print(f"  Passed Tests         : {passed_tests} [PASS]")
    print(f"  Failed Tests         : {failed_tests}")
    print(f"  Errored Tests        : {errored_tests}")
    
    if result.wasSuccessful():
        print("\n  >>> STATUS: ALL TESTS PASSED SUCCESSFULLY! (100% Pass Rate) <<<")
    else:
        print("\n  >>> STATUS: SOME TESTS FAILED <<<")
    print("-" * 70 + "\n")

    return 0 if result.wasSuccessful() else 1

if __name__ == "__main__":
    exit_code = run_all_tests()
    sys.exit(exit_code)
