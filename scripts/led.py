from backend.models.test_result import TestResult, TestStatus


def led(context):

    result = TestResult()

    flux = context.instruments.led.measure_flux()

    result.actual_value = flux

    result.add_log("Measuring LED Flux")

    result.test_result = TestStatus.PASS
    
    context.executor.wait(1)
    context.executor.check_pause()
    context.executor.wait(1)

    return result

