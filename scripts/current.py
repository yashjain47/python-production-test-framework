from backend.models.test_result import TestResult, TestStatus


def current(context):

    # result.test_log = "Power Supply ON"

    result = TestResult()

    context.executor.check_pause()
    current = context.instruments.dmm.measure_current()

    result.actual_value = current
    result.reference_value = "1.45-1.60 A"

    context.executor.check_pause()

    if 1.45 <= current <= 1.60:
        result.test_result = TestStatus.PASS
    else:
        result.test_result = TestStatus.FAIL

    result.add_log("Current measured successfully")

    return result