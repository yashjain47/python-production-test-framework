import time
from backend.models.test_result import TestResult, TestStatus


def testtimeout(context):

    time.sleep(1)
    result = TestResult()
    result.test_result = TestStatus.PASS

    return result