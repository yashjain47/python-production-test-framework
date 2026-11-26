from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from backend.execution.runtime.runtime_context import (
    RuntimeContext,
)


@dataclass
class DUT:
    """
    State and runtime owned by one DUT slot.
    """

    slot: int

    serial: str = ""
    model: str = ""
    batch: str = ""
    mac: str = ""

    status: str = "IDLE"
    progress: int = 0

    current_step: str = ""
    current_stage: str = ""

    overall_result: str = ""

    results: list[Any] = field(
        default_factory=list
    )

    fail_testcases: list[str] = field(
        default_factory=list
    )

    fail_logs: list[str] = field(
        default_factory=list
    )

    live_values: dict[str, Any] = field(
        default_factory=dict
    )

    extras: dict[str, Any] = field(
        default_factory=dict
    )

    runtime: RuntimeContext = field(
        init=False
    )

    context: Any = field(
        default=None,
        repr=False,
    )

    executor: Any = field(
        default=None,
        repr=False,
    )

    worker: Any = field(
        default=None,
        repr=False,
    )

    report: Any = field(
        default=None,
        repr=False,
    )

    def __post_init__(self) -> None:

        if not 1 <= int(self.slot) <= 10:

            raise ValueError(
                "DUT slot must be between 1 and 10."
            )

        self.slot = int(self.slot)

        self.runtime = RuntimeContext(
            slot_id=self.slot
        )

    @property
    def slot_id(self) -> int:

        return self.slot

    @property
    def busy(self) -> bool:

        return self.status in {
            "RUNNING",
            "PAUSED",
            "STOPPING",
        }

    def set_identity(
        self,
        serial: str,
        model: str = "",
        batch: str = "",
        mac: str = "",
    ) -> None:

        self.serial = serial.strip()
        self.model = model.strip()
        self.batch = batch.strip()
        self.mac = mac.strip()

    def reset(
        self,
        clear_identity: bool = True,
    ) -> None:

        if clear_identity:

            self.serial = ""
            self.model = ""
            self.batch = ""
            self.mac = ""

        self.status = "IDLE"
        self.progress = 0

        self.current_step = ""
        self.current_stage = ""

        self.overall_result = ""

        self.results.clear()
        self.fail_testcases.clear()
        self.fail_logs.clear()

        self.live_values.clear()
        self.extras.clear()

        self.report = None

        self.runtime.reset()