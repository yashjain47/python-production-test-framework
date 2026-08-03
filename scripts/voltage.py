from backend.models.test_result import TestResult, TestStatus



def voltage(context):

    result = TestResult()

    context.executor.check_pause()
 
    voltage = context.measure_with_retry(
        instrument=context.instruments.dmm,
        function="measure_voltage"
    )


    result.actual_value = voltage
    result.reference_value = "11.5-12.5 V"


    context.executor.check_pause()
    if 11.8 <= voltage <= 12.2:
        result.test_result = TestStatus.PASS
        result.test_output = "Voltage within limits"

    else:
        result.test_result = TestStatus.FAIL
        result.test_output = "Voltage out of limits"

    result.add_log("Voltage measured successfully")

    return result