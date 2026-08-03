from backend.models.test_result import TestResult, TestStatus


def power_on(context):


    result = TestResult()
    
    context.instruments.psu.power_on()
    result.add_log("Power Supply ON")
    result.test_result = TestStatus.PASS
    
    return result