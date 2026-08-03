from datetime import datetime


class RuntimeContext:
    """
    Runtime Context

    Everything required during execution
    is stored here.

    Executor, Test Steps, MES,
    Report Generator all use this object.
    """

    def __init__(self):

        # -------------------------------
        # CONFIGURATION
        # -------------------------------

        self.general = {}
        self.station = {}
        self.execution = {}
        self.limits = {}
        self.firmware = {}
        self.instruments = {}
        self.server = {}
        self.report = {}

        # -------------------------------
        # LIVE DATA
        # -------------------------------

        self.operator = None
        self.dut = None

        # -------------------------------
        # EXECUTION
        # -------------------------------

        self.results = []
        self.current_step = ""
        self.current_retry = 0
        self.overall_result = True
        self.fail_log = []
        self.fail_testcase = []

        # -------------------------------
        # TIME
        # -------------------------------

        self.start_time = None
        self.end_time = None
        self.execution_time = ""

        # -------------------------------
        # FLAGS
        # -------------------------------

        self.pause = False
        self.stop = False
        self.abort = False
        self.upload_required = True
        self.generate_report = True


    def start(self):
        self.start_time = datetime.now()


    def finish(self):
        self.end_time = datetime.now()
        self.execution_time = str(self.end_time-self.start_time).split(".")[0]


    def reset(self):

        self.results.clear()
        self.current_step = ""
        self.current_retry = 0
        self.overall_result = True
        self.start_time = None
        self.end_time = None
        self.execution_time = ""