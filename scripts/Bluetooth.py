from backend.logging.logger import *
from app.messagebox import MessageBox
from backend.models.test_result import TestResult, TestStatus


def Bluetooth(context):

    # MANDATORY
    result = TestResult()
    context.executor.check_pause()



    # CODE
    result.reference_value = "VVDN_LPPT"
    response = MessageBox.msg_popup_yes_no("Please Turn On the 'BLUETOOTH' device and Check the Bluetooth Manage List.\n\nNOTE : List Should Not be Empty ","BLUETOOTH TEST ? ")

    if response == "YES":
        result.test_result = TestStatus.PASS
        result.add_log("Bluetooth Test PASSED")
        result.actual_value = "VVDN_LPPT 1-0"

    else:
        result.actual_value = "Bluetooth Not Found"
        result.test_result = TestStatus.FAIL
        result.add_log("Bluetooth Test FAILED")

    result.extras['Bluetooth_version'] = "3.5"


    # MANDATORY
    context.executor.check_pause()
    return result