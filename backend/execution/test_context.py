from instruments.common.instrument_manager import InstrumentManager
from backend.execution.context_models import (OperatorContext, DUTContext, StationContext)

class TestContext:

    def __init__(self):

        self.dut = DUTContext()
        self.station = StationContext()
        self.operator = OperatorContext()
        self.instruments = InstrumentManager()

        self.results = []
        self.executor = None
        self.start_time = None
        self.end_time = None
        self.execution_time = ""



    def reset(self):

        self.results.clear()
        self.end_time = None
        self.start_time = None
        self.dut.model = ""
        self.dut.batch = ""
        self.dut.serial = ""
        self.execution_time = ""




test_context = TestContext()