from app.messagebox import MessageBox
from backend.logging.logger import *
from backend.models.test_result import TestResult, TestStatus

def SLEEP_TEST(context):

    # MANDATORY
    result = TestResult()
    context.executor.check_pause()

    # CODE
    response = MessageBox.msg_popup_yes_no("sleeps the device properly and power LED should OFF\n\n\n\nNOTE: Sytem going in to sleep mode below 3 to 5 sec and LED should OFF","SLEEP TEST ? ")

    if response == "YES":
        result.test_result = TestStatus.PASS
        result.add_log("SLEEP Test PASSED")

    else:
        result.test_result = TestStatus.FAIL
        result.add_log("SLEEP Test FAILED")


    # MANDATORY
    context.executor.check_pause()
    return result