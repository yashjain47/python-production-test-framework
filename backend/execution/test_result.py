from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Mapping


class TestStatus(str, Enum):

    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"
    SKIP = "SKIP"
    TIMEOUT = "TIMEOUT"
    ABORT = "ABORT"

    def __str__(self) -> str:
        return self.value

    @classmethod
    def normalize(cls, value: Any) -> "TestStatus":

        if isinstance(value, cls):
            return value

        if isinstance(value, bool):
            return (cls.PASS if value else cls.FAIL)

        text = str(value or cls.ERROR.value).strip().upper()

        aliases = {
            "PASSED": cls.PASS,
            "SUCCESS": cls.PASS,
            "SUCCESSFUL": cls.PASS,
            "TRUE": cls.PASS,

            "FAILED": cls.FAIL,
            "FALSE": cls.FAIL,

            "EXCEPTION": cls.ERROR,
            "SKIPPED": cls.SKIP,

            "CANCELLED": cls.ABORT,
            "CANCELED": cls.ABORT,
            "STOPPED": cls.ABORT,
        }

        if text in aliases:
            return aliases[text]

        try:
            return cls(text)

        except ValueError:
            return cls.ERROR


@dataclass
class TestResult:
    """
    Result returned by one testcase.

    Mandatory test output:
        test_result
        test_log
        actual_value
        reference_value

    Optional:
        error_message
        extras
    """

    test_name: str = ""
    test_result: str = (TestStatus.ERROR.value)
    test_log: list[str] = field(default_factory=list)
    test_output: Any = None
    actual_value: Any = None
    reference_value: Any = None
    error_message: str = ""
    extras: dict[str, Any] = field(default_factory=dict)
    slot_id: int = 1
    attempt: int = 1
    start_time: datetime | None = None
    end_time: datetime | None = None
    execution_time: float = 0.0


    def __post_init__(self):

        self.test_name = str(self.test_name or "").strip()
        self.test_result = (TestStatus.normalize(self.test_result).value)
        self.slot_id = int(self.slot_id)
        self.attempt = max(1, int(self.attempt))

        if self.test_log is None:
            self.test_log = []

        elif isinstance(self.test_log, str, ):
            self.test_log = [self.test_log]

        else:
            self.test_log = [str(message) for message in self.test_log]

        if self.start_time is None:
            self.start_time = (datetime.now())

        if self.end_time is not None:
            self._update_execution_time()

    # ---------------------------------------------------------
    # Status
    # ---------------------------------------------------------

    @property
    def status(self) -> str:

        return self.test_result

    @status.setter
    def status(self, value: Any,):
        self.test_result = (TestStatus.normalize(value).value)

    @property
    def passed(self) -> bool:
        return (self.test_result == TestStatus.PASS.value)

    @property
    def failed(self) -> bool:

        return self.test_result in {
            TestStatus.FAIL.value,
            TestStatus.ERROR.value,
            TestStatus.TIMEOUT.value,
            TestStatus.ABORT.value,
        }

    @property
    def skipped(self) -> bool:
        return (self.test_result == TestStatus.SKIP.value)

    # ---------------------------------------------------------
    # Logs
    # ---------------------------------------------------------

    def add_log(
        self,
        message: Any,
    ) -> None:

        if message is None:
            return

        self.test_log.append(
            str(message)
        )

    def add_logs(
        self,
        messages: list[Any],
    ) -> None:

        for message in messages:
            self.add_log(message)

    # ---------------------------------------------------------
    # Extras
    # ---------------------------------------------------------

    def add_extra(
        self,
        key: str,
        value: Any,
    ) -> None:

        self.extras[
            str(key)
        ] = value

    # ---------------------------------------------------------
    # Finish
    # ---------------------------------------------------------

    def finish(
        self,
        status: Any | None = None,
    ) -> "TestResult":

        if status is not None:

            self.test_result = (
                TestStatus
                .normalize(status)
                .value
            )

        self.end_time = (
            datetime.now()
        )

        self._update_execution_time()

        return self

    def _update_execution_time(
        self,
    ) -> None:

        if (
            self.start_time is None
            or self.end_time is None
        ):
            self.execution_time = 0.0
            return

        self.execution_time = round(
            max(
                0.0,
                (
                    self.end_time
                    - self.start_time
                ).total_seconds(),
            ),
            3,
        )

    # ---------------------------------------------------------
    # Serialization
    # ---------------------------------------------------------

    def to_dict(self,) -> dict[str, Any]:

        return {

            "slot_id":
                self.slot_id,

            "test_name":
                self.test_name,

            "test_result":
                self.test_result,

            "test_log":
                list(self.test_log),
                
            "test_output":
                self.test_output,

            "actual_value":
                self.actual_value,

            "reference_value":
                self.reference_value,

            "error_message":
                self.error_message,

            "attempt":
                self.attempt,

            "start_time":
                (
                    self.start_time.isoformat()
                    if self.start_time
                    else ""
                ),

            "end_time":
                (
                    self.end_time.isoformat()
                    if self.end_time
                    else ""
                ),

            "execution_time":
                self.execution_time,

            "extras":
                dict(self.extras),
        }

    # ---------------------------------------------------------
    # Factory
    # ---------------------------------------------------------

    @classmethod
    def from_raw(cls, raw_result: Any, *, test_name: str, slot_id: int, attempt: int, ) -> "TestResult":

        if isinstance(raw_result, cls,):

            result = raw_result

            if not result.test_name:
                result.test_name = (test_name)

            result.slot_id = (slot_id)

            result.attempt = (attempt)

            if result.end_time is None:
                result.finish()

            return result
        
        
        
        
        # -------------------------------------------------
        # Handle TestResult objects from other modules
        # -------------------------------------------------

        if (hasattr(raw_result, "test_result") and hasattr(raw_result, "test_log")):

            raw_logs = getattr(
                raw_result,
                "test_log",
                [],
            ) or []

            if isinstance(raw_logs, str):
                raw_logs = [raw_logs]

            result = cls(

                test_name=(
                    getattr(
                        raw_result,
                        "test_name",
                        "",
                    )
                    or test_name
                ),

                test_result=getattr(
                    raw_result,
                    "test_result",
                    TestStatus.ERROR.value,
                ),

                test_log=list(raw_logs),

                test_output=getattr(
                    raw_result,
                    "test_output",
                    None,
                ),

                actual_value=getattr(
                    raw_result,
                    "actual_value",
                    None,
                ),

                reference_value=getattr(
                    raw_result,
                    "reference_value",
                    None,
                ),

                error_message=str(
                    getattr(
                        raw_result,
                        "error_message",
                        "",
                    ) or ""
                ),

                extras=dict(
                    getattr(
                        raw_result,
                        "extras",
                        {},
                    ) or {}
                ),

                slot_id=slot_id,

                attempt=attempt,
            )

            return result.finish()

        if isinstance(raw_result, Mapping,):

            raw_logs = raw_result.get(
                "test_log",
                raw_result.get(
                    "logs",
                    [],
                ),
            )

            if isinstance(
                raw_logs,
                str,
            ):
                raw_logs = [
                    raw_logs
                ]

            result = cls(

                test_name=str(
                    raw_result.get(
                        "test_name",
                        test_name,
                    )
                ),

                test_result=(
                    raw_result.get(
                        "test_result",
                        raw_result.get(
                            "status",
                            raw_result.get(
                                "result",
                                TestStatus.ERROR.value,
                            ),
                        ),
                    )
                ),

                test_log=list(
                    raw_logs or []
                ),

                actual_value=(
                    raw_result.get(
                        "actual_value",
                        raw_result.get(
                            "actual",
                        ),
                    )
                ),

                reference_value=(
                    raw_result.get(
                        "reference_value",
                        raw_result.get(
                            "reference",
                        ),
                    )
                ),

                error_message=str(
                    raw_result.get(
                        "error_message",
                        raw_result.get(
                            "error",
                            "",
                        ),
                    )
                    or ""
                ),

                slot_id=slot_id,

                attempt=attempt,

                extras=dict(
                    raw_result.get(
                        "extras",
                        {},
                    )
                    or {}
                ),
            )

            return result.finish()

        if isinstance(
            raw_result,
            tuple,
        ):

            status = (
                raw_result[0]
                if len(raw_result) > 0
                else TestStatus.ERROR.value
            )

            actual = (
                raw_result[1]
                if len(raw_result) > 1
                else None
            )

            reference = (
                raw_result[2]
                if len(raw_result) > 2
                else None
            )

            logs = (
                raw_result[3]
                if len(raw_result) > 3
                else []
            )

            if isinstance(
                logs,
                str,
            ):
                logs = [logs]

            return cls(

                test_name=test_name,

                test_result=status,

                actual_value=actual,

                reference_value=reference,

                test_log=list(
                    logs or []
                ),

                slot_id=slot_id,

                attempt=attempt,

            ).finish()

        if isinstance(
            raw_result,
            bool,
        ):

            return cls(

                test_name=test_name,

                test_result=(
                    TestStatus.PASS.value
                    if raw_result
                    else TestStatus.FAIL.value
                ),

                slot_id=slot_id,

                attempt=attempt,

            ).finish()

        if raw_result is None:

            return cls(

                test_name=test_name,

                test_result=(
                    TestStatus.ERROR.value
                ),

                error_message=(
                    "Test returned None."
                ),

                slot_id=slot_id,

                attempt=attempt,

            ).finish()

        return cls(

            test_name=test_name,

            test_result=(
                TestStatus.PASS.value
            ),

            actual_value=(
                raw_result
            ),

            slot_id=slot_id,

            attempt=attempt,

        ).finish()