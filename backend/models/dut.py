from dataclasses import dataclass, field
from typing import Any

from backend.runtime.runtime import Runtime


@dataclass
class DUT:
    """
    Represents one DUT slot in a station.

    Every DUT has its own:
        - Runtime
        - Execution state
        - Report
        - Measurements
        - Results
        - Progress
    """

    # -----------------------------------------
    # Slot Information
    # -----------------------------------------

    slot: int

    # -----------------------------------------
    # DUT Information
    # -----------------------------------------

    serial: str = ""
    model: str = ""
    batch: str = ""

    # -----------------------------------------
    # Runtime
    # -----------------------------------------

    runtime: Runtime = field(default_factory=Runtime)

    # -----------------------------------------
    # Execution
    # -----------------------------------------

    status: str = "IDLE"
    progress: int = 0
    current_step: str = ""
    current_stage: str = ""

    # -----------------------------------------
    # Results
    # -----------------------------------------

    overall_result: str = ""
    results: list = field(default_factory=list)
    fail_testcases: list[str] = field(default_factory=list)
    fail_logs: list[str] = field(default_factory=list)

    # -----------------------------------------
    # Live Data
    # -----------------------------------------

    measurements: dict = field(default_factory=dict)
    extras: dict = field(default_factory=dict)

    # -----------------------------------------
    # Objects
    # -----------------------------------------

    executor: Any = None
    worker: Any = None
    report: Any = None

    # -----------------------------------------
    # Helpers
    # -----------------------------------------

    def reset(self):

        self.serial = ""
        self.model = ""
        self.batch = ""

        self.status = "IDLE"

        self.progress = 0

        self.current_step = ""

        self.current_stage = ""

        self.overall_result = ""

        self.results.clear()

        self.fail_testcases.clear()

        self.fail_logs.clear()

        self.measurements.clear()

        self.extras.clear()

        self.runtime.reset()
