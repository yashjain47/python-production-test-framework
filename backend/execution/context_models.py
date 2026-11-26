from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class OperatorContext:

    id: str = ""
    name: str = ""
    role: str = "OPERATOR"

    def reset(self) -> None:

        self.id = ""
        self.name = ""
        self.role = "OPERATOR"


@dataclass
class DUTContext:

    slot_id: int = 1

    serial: str = ""
    model: str = ""
    batch: str = ""
    mac: str = ""

    status: str = "IDLE"
    progress: int = 0

    current_step: str = ""
    overall_result: str = ""

    extras: dict[str, Any] = field(
        default_factory=dict
    )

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
        self.overall_result = ""

        self.extras.clear()


@dataclass
class StationContext:

    station_id: str = ""
    station_name: str = ""
    line_name: str = ""

    execution_mode: str = "SERIES"
    dut_count: int = 1

    target_cycle_time: int = 45

    @classmethod
    def from_mapping(
        cls,
        data: dict[str, Any],
    ) -> "StationContext":

        return cls(
            station_id=str(
                data.get("station_id", "")
            ),
            station_name=str(
                data.get("station_name", "")
            ),
            line_name=str(
                data.get("line_name", "")
            ),
            execution_mode=str(
                data.get(
                    "execution_mode",
                    "SERIES",
                )
            ).upper(),
            dut_count=int(
                data.get("dut_count", 1)
            ),
            target_cycle_time=int(
                data.get(
                    "target_cycle_time",
                    45,
                )
            ),
        )