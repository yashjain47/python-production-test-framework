from backend.models.test_result import TestResult, TestStatus


def functional(context):

    result = TestResult()

    context.executor.check_pause()
    result.add_log("Running Functional Test")
    context.executor.wait(1)

    result.test_result = TestStatus.PASS
    return result 