***************************************
********** DEVELOPER'S GUIDE **********
***************************************




>> The Production Test Framework is designed so that developers only need to create test steps. They do not need to modify the execution engine, UI, reporting system, or thread management.

The framework automatically handles:

> Loading test plans
> Executing test steps
> Logging
> Progress updates
> Real-time measurement display
> Report generation (CSV, XLSX, PDF)
> Runtime calculation
> PASS/FAIL handling
> MES upload
> Test history





# ================================================================================
# ================================================================================
# ================================================================================




A developer only needs to:

> Create a Python test step.
> Add it to the test plan JSON.

Production_test_system/
opentap_tests/
│
├── plans/
│      production.json
│
└── steps/
       power_on.py
       voltage.py
       current.py
       led.py
       flash.py
       wifi.py
       bluetooth.py
       barcode.py


>> Test Plan

The developer must add the new step to:
> opentap_tests/plans/production.json

[
    {
        "name":"Power ON",
        "module":"power_on",
        "enabled":true
    },
    {
        "name":"Voltage Test",
        "module":"voltage",
        "enabled":true
    },
    {
        "name":"Flash Firmware",
        "module":"flash",
        "enabled":true
    }
]






# ================================================================================
# ================================================================================
# ================================================================================

> [NOTE] : File Name and Functiona Nae should be same.

Functiona Name: module(context)
like:   
                
    def power_on(context):

        result = TestResult("Voltage Test")
        ...
        return result

> Always return a TestResult.




# ================================================================================
# ================================================================================
# ================================================================================


[AVAILABLE CONTEXT OBJECT]
The framework passes one object called: context

> context.operator.id                       :   Operator ID
> context.operator.name                     :   Operator Name
> context.dut.serial                        :   DUT Serial Number
> context.dut.model                         :   DUT Model
> context.dut.batch                         :   DUT Batch
> context.station.station_id                :   DUT Station ID
> context.station.station_name              :   DUT Station Name
> context.instruments.psu                   :   Power Supply Object
> context.instruments.dmm                   :   DMM Object
> context.instruments.relay                 :   Relay object
> context.executor.wait(5)                  :   Time Sleep
> context.results                           :   Results like Fun_Args


[SHARED VARIABLES]
Use shared variables when data is required in another test step.

> context.variables["Firmware"] = version
> context.variables["MAC"] = mac
> context.variables["OTP"] = otp




[NOTE] : Inside Testcases Mandatory Fields: like Test_return, Tets_log, Test_output, Reference_values, Actual_values


Creating TestResult
> result = TestResult("Voltage Test")


PASS / FAIL
> result.test_result = "PASS"
or 
> result.test_result = "FAIL"


Logging
> result.add_log("Power Supply ON")
> result.add_log("Voltage measured")


Test Output
> result.test_output = "Voltage within limits"


Measurements
> result.add_measurement(
    name="Voltage",
    actual=12.04,
    reference="11.5-12.5",
    unit="V"
)


Error Message
> result.error_message = "Unable to communicate with DMM"



>> COMPLETE EXAMPLE 


Filename = voltage.py
Filepath = opentap_steps/plan/voltage.py



from backend.models.test_result import TestResult, TestStatus

def voltage(context):

    result = TestResult()

    result.add_log("Measuring Voltage")

    voltage = context.instruments.dmm.measure_voltage()

    result.add_measurement(
        actual=voltage,
        reference="11.5-12.5",
        unit="V"
    )

    if 11.5 <= voltage <= 12.5:

        result.test_result = TestStatus.PASS
        result.test_output = "Voltage within limits"

    else:

        result.test_result = TestStatus.FAIL
        result.error_message = "Voltage out of range"

    return result





| Field            | Type      | Required | Description              |
| ---------------- | --------- | -------- | ------------------------ |
| `test_name`      | str       | Yes      | Display name of the test |
| `test_result`    | str       | Yes      | PASS / FAIL              |
| `measurements`   | list      | Optional | One or more measurements |
| `test_log`       | list[str] | Optional | Execution logs           |
| `test_output`    | str       | Optional | Summary shown in reports |
| `execution_time` | float     | Optional | Step execution duration  |
| `error_message`  | str       | Optional | Failure reason           |







# ================================================================================
# ================================================================================
# ================================================================================



INSTRUMENTS:


DMM
Power Supply
Relay
LED Analyzer.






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





from app.messagebox import MessageBox
from backend.models.test_result import TestResult, TestStatus

def Bluetooth(context):

    # MANDATORY
    result = TestResult()
    context.executor.check_pause()

    # Code


    # MANDATORY
    context.executor.check_pause()
    return result