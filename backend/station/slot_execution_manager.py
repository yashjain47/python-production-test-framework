from __future__ import annotations

from threading import RLock
from typing import Iterable

from backend.models.dut import DUT
from backend.station.station_manager import (
    StationManager,
)


class SlotExecutionManager:
    """
    High-level helper for controlling individual DUT slots.

    Keeps UI code independent from the internal
    StationManager implementation.
    """

    def __init__(
        self,
        station_manager: StationManager,
    ):
        self.station_manager = (
            station_manager
        )

        self._lock = RLock()

    def ready_slots(
        self,
    ) -> list[int]:

        return [
            dut.slot_id
            for dut
            in self.station_manager
            .dut_manager
            .ready()
        ]

    def running_slots(
        self,
    ) -> list[int]:

        return [
            dut.slot_id
            for dut
            in self.station_manager
            .dut_manager
            .running()
        ]

    def completed_slots(
        self,
    ) -> list[int]:

        return [
            dut.slot_id
            for dut
            in self.station_manager
            .dut_manager
            .completed()
        ]

    def start(
        self,
        slot_ids: Iterable[int] | None = None,
    ):
        return self.station_manager.start_slots(
            slot_ids
        )

    def stop(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:

        self.station_manager.stop_slots(
            slot_ids
        )

    def pause(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:

        self.station_manager.pause_slots(
            slot_ids
        )

    def resume(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:

        self.station_manager.resume_slots(
            slot_ids
        )

    def abort(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:

        self.station_manager.abort_slots(
            slot_ids
        )

    def reset(
        self,
        slot_ids: Iterable[int] | None = None,
        clear_identity: bool = True,
    ) -> None:

        self.station_manager.reset_slots(
            slot_ids,
            clear_identity=clear_identity,
        )

    def get_slot(
        self,
        slot_id: int,
    ) -> DUT:

        return self.station_manager.slot(
            slot_id
        )

    def snapshot(
        self,
    ) -> list[dict]:

        return (
            self.station_manager
            .dut_manager
            .snapshot()
        )