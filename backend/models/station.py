from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from threading import RLock
from typing import Any

from backend.models.dut import DUT
from backend.station.execution_mode import (
    ExecutionMode,
)


@dataclass
class Station:

    station_id: str = ""
    station_name: str = ""
    line_name: str = ""

    execution_mode: ExecutionMode = (
        ExecutionMode.SERIES
    )

    dut_count: int = 1
    target_cycle_time: int = 45

    operator_login_required: bool = True
    allow_offline_mode: bool = False

    statistics_date: str = field(
        default_factory=lambda: (
            date.today().isoformat()
        )
    )

    passed: int = 0
    failed: int = 0
    total: int = 0

    yield_percent: float = 0.0

    duts: list[DUT] = field(
        default_factory=list
    )

    _statistics_lock: RLock = field(
        default_factory=RLock,
        init=False,
        repr=False,
    )

    def __post_init__(self) -> None:

        self.execution_mode = (
            ExecutionMode.from_value(
                self.execution_mode
            )
        )

        self.dut_count = int(
            self.dut_count
        )

        if not 1 <= self.dut_count <= 10:

            raise ValueError(
                "dut_count must be between 1 and 10."
            )

        self.create_duts()
        self.ensure_daily_statistics()

    @classmethod
    def from_config(
        cls,
        data: dict[str, Any],
    ) -> "Station":

        return cls(
            station_id=str(
                data.get(
                    "station_id",
                    "",
                )
            ),
            station_name=str(
                data.get(
                    "station_name",
                    "",
                )
            ),
            line_name=str(
                data.get(
                    "line_name",
                    "",
                )
            ),
            execution_mode=(
                ExecutionMode.from_value(
                    data.get(
                        "execution_mode",
                        ExecutionMode.SERIES.value,
                    )
                )
            ),
            dut_count=int(
                data.get(
                    "dut_count",
                    1,
                )
            ),
            target_cycle_time=int(
                data.get(
                    "target_cycle_time",
                    45,
                )
            ),
            operator_login_required=bool(
                data.get(
                    "operator_login_required",
                    True,
                )
            ),
            allow_offline_mode=bool(
                data.get(
                    "allow_offline_mode",
                    False,
                )
            ),
            statistics_date=str(
                data.get(
                    "statistics_date",
                    date.today().isoformat(),
                )
            ),
            passed=int(
                data.get(
                    "pass",
                    0,
                )
            ),
            failed=int(
                data.get(
                    "fail",
                    0,
                )
            ),
            total=int(
                data.get(
                    "total",
                    0,
                )
            ),
            yield_percent=float(
                data.get(
                    "yield",
                    0.0,
                )
            ),
        )

    def create_duts(self) -> None:

        existing = {
            dut.slot_id: dut
            for dut in self.duts
        }

        self.duts = [
            existing.get(
                slot,
                DUT(slot=slot),
            )
            for slot in range(
                1,
                self.dut_count + 1,
            )
        ]

    def get_dut(
        self,
        slot: int,
    ) -> DUT:

        slot = int(slot)

        if not 1 <= slot <= self.dut_count:

            raise IndexError(
                f"Invalid DUT slot {slot}."
            )

        return self.duts[slot - 1]

    def ensure_daily_statistics(
        self,
    ) -> bool:

        today = date.today().isoformat()

        if self.statistics_date == today:
            return False

        self.statistics_date = today

        self.passed = 0
        self.failed = 0
        self.total = 0

        self.yield_percent = 0.0

        return True

    def record_result(
        self,
        result: str,
    ) -> None:

        with self._statistics_lock:

            self.ensure_daily_statistics()

            normalized = (
                str(result)
                .strip()
                .upper()
            )

            if normalized == "PASS":

                self.passed += 1

            elif normalized in {
                "FAIL",
                "ERROR",
                "TIMEOUT",
                "ABORT",
            }:

                self.failed += 1

            else:
                return

            self.total = (
                self.passed
                + self.failed
            )

            self.yield_percent = round(
                (
                    self.passed
                    / self.total
                    * 100
                )
                if self.total
                else 0.0,
                2,
            )

    def statistics_payload(
        self,
    ) -> dict[str, Any]:

        return {
            "statistics_date": (
                self.statistics_date
            ),
            "pass": self.passed,
            "fail": self.failed,
            "total": self.total,
            "yield": self.yield_percent,
        }

    def reset_all_duts(
        self,
        clear_identity: bool = True,
    ) -> None:

        for dut in self.duts:

            dut.reset(
                clear_identity=clear_identity
            )