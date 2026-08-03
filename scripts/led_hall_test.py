from app.messagebox import MessageBox
from backend.logging.logger import *
from backend.models.test_result import TestResult, TestStatus

"""
TESTCASE TERMS

:::::::::::::::::: INPUT ::::::::::::::::::

TestContext:

    dut.serial: str = ""
    dut.model: str = ""
    dut.batch: str = ""

    operator.id: str = ""
    operator.name: str = ""

    station.station_id: str = ""
    station.station_name: str = ""

    instruments = InstrumentManager()

    results = []
    end_time = None
    executor = None
    start_time = None
    execution_time = ""


    

context.executor.pause()            >>  For Pausing
context.executor.resume()           >>  For Resuming
context.executor.check_pause()      >>  Checking for Pause
context.executor.wait(seconds)      >>  Time Delay
 


:::::::::::::::::: OUTPUT/RESULT ::::::::::::::::::

TestResult

    test_name       : str = ""                                                  # For Testcase Name (Voltage Test)
    test_result     : TestStatus = TestStatus.FAIL                              # For test-return   (PASS/FAIL/SKIP/ERROR)
    test_output     : str = ""                                                  # For Test Output   (Optional) 
    actual_value    : Any = None                                                # Actual Value      (Optional)
    reference_value : Any = None                                                # Reference Value   (Optional)
    error_message   : Any = ""                                                  # For Error         (Optional) 
    test_log        : list[str] = field(default_factory=list)                   # Testing Logs
    measurements    : list[Measurement] = field(default_factory=list)           # Measurement       (Voltage (name="Voltage",actual="1.2v", reference="11.5-12.5", unit="V"))

    
TestStatus

    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"
    SKIP = "SKIP"
    ABORT = "ABORT"
    TIMEOUT = "TIMEOUT"

"""


def LED_HALL_TEST(context):

    # MANDATORY
    result = TestResult()
    context.executor.check_pause()

    # CODE
    response = MessageBox.msg_popup_yes_no("Please Check LED, CAPLOCKS Button [by pressing] & Power Button\n\n\nLED GLOWING!", "Led Test")

    if response == "YES":
        result.test_result = TestStatus.PASS
        result.add_log("LED Test PASSED")

    else:
        result.test_result = TestStatus.FAIL
        result.add_log("LED Test FAILED")



    if result.test_result == TestStatus.PASS:

        response = MessageBox.msg_popup_yes_no("Close the Window and Open it to Check Hall Sensor OR Place a magnet near sensor to test it.","Hall Sensor Test")

        if response == "YES":
            result.test_result = TestStatus.PASS
            result.add_log("Hall Test PASSED")

        else:
            result.test_result = TestStatus.FAIL
            result.add_log("Hall Test FAILED")

    else:
        result.test_result = TestStatus.FAIL
        result.add_log("LED FAILED")


    # MANDATORY
    context.executor.check_pause()
    return result