from typing import Any
from dataclasses import dataclass, field






class TestStatus():
    """ Only for Test Return """

    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"
    SKIP = "SKIP"
    ABORT = "ABORT"
    TIMEOUT = "TIMEOUT"





@dataclass
class TestResult:
    """ Data Class for Test Results """

    test_name       : str = ""                                                  # For Testcase Name (Voltage Test)
    test_result     : str = TestStatus.FAIL                                     # For test-return   (PASS/FAIL/SKIP/ERROR)

    test_log        : list[str] = field(default_factory=list)                   # Testing Logs
    test_output     : Any = None                                                # Testing Outputs

    actual_value    : Any = None                                                # Actual Value      (Optional)
    reference_value : Any = None                                                # Reference Value   (Optional)

    error_message   : Any = ""                                                  # For Error         (Optional) 
    extras          : dict[str, Any] = field(default_factory=dict)


    # execution_time: float = 0.0
    # attempt: int = 1
    # step_number: int = 0
    # start_time: datetime | None = None
    # end_time: datetime | None = None

    def add_log(self, message):
        self.test_log.append(message)

    
    def add_extra(self, key, value):
        self.extras[key] = value





