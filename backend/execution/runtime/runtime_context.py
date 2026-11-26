from __future__ import annotations

from datetime import datetime
from threading import RLock
from typing import Any


class RuntimeContext:
    """
    Runtime state owned by one DUT slot.
    """

    def __init__(self, slot_id: int = 1):

        self.slot_id = slot_id
        self._lock = RLock()

        # -----------------------------------------
        # Configuration snapshots
        # -----------------------------------------

        self.general: dict[str, Any] = {}
        self.station: dict[str, Any] = {}
        self.execution: dict[str, Any] = {}
        self.limits: dict[str, Any] = {}
        self.firmware: dict[str, Any] = {}
        self.instruments: dict[str, Any] = {}
        self.server: dict[str, Any] = {}
        self.report: dict[str, Any] = {}

        # -----------------------------------------
        # Live references
        # -----------------------------------------

        self.operator: Any = None
        self.dut: Any = None

        # -----------------------------------------
        # Execution
        # -----------------------------------------

        self.results: list[Any] = []

        self.current_step: str = ""
        self.current_retry: int = 0

        self.overall_result: bool = True

        self.fail_log: list[str] = []
        self.fail_testcase: list[str] = []

        # -----------------------------------------
        # Time
        # -----------------------------------------

        self.start_time: datetime | None = None
        self.end_time: datetime | None = None
        self.execution_time: str = "00:00:00"

        # -----------------------------------------
        # Control flags
        # -----------------------------------------

        self.pause: bool = False
        self.stop: bool = False
        self.abort: bool = False

        self.upload_required: bool = True
        self.generate_report: bool = True

    @property
    def is_running(self) -> bool:

        return (
            self.start_time is not None
            and self.end_time is None
            and not self.stop
        )

    def start(self) -> None:

        with self._lock:

            self.start_time = datetime.now()
            self.end_time = None

            self.execution_time = "00:00:00"

            self.stop = False
            self.abort = False
            self.pause = False

            self.overall_result = True

    def finish(self) -> None:

        with self._lock:

            self.end_time = datetime.now()

            if self.start_time is None:

                self.execution_time = "00:00:00"
                return

            elapsed = self.end_time - self.start_time

            total_seconds = max(
                0,
                int(elapsed.total_seconds()),
            )

            hours, remainder = divmod(
                total_seconds,
                3600,
            )

            minutes, seconds = divmod(
                remainder,
                60,
            )

            self.execution_time = (
                f"{hours:02d}:"
                f"{minutes:02d}:"
                f"{seconds:02d}"
            )

    def mark_failed(
        self,
        testcase: str = "",
        error: str = "",
    ) -> None:

        with self._lock:

            self.overall_result = False

            if (
                testcase
                and testcase not in self.fail_testcase
            ):
                self.fail_testcase.append(testcase)

            if error:
                self.fail_log.append(str(error))

    def reset(self) -> None:

        with self._lock:

            self.results.clear()

            self.current_step = ""
            self.current_retry = 0

            self.overall_result = True

            self.fail_log.clear()
            self.fail_testcase.clear()

            self.start_time = None
            self.end_time = None
            self.execution_time = "00:00:00"

            self.pause = False
            self.stop = False
            self.abort = False

            self.upload_required = True
            self.generate_report = True

    def snapshot(self) -> dict[str, Any]:

        with self._lock:

            return {
                "slot_id": self.slot_id,
                "current_step": self.current_step,
                "current_retry": self.current_retry,
                "overall_result": self.overall_result,
                "execution_time": self.execution_time,
                "stop": self.stop,
                "pause": self.pause,
                "abort": self.abort,
                "fail_testcase": list(
                    self.fail_testcase
                ),
                "fail_log": list(
                    self.fail_log
                ),
            }