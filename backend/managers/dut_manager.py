from __future__ import annotations

from threading import RLock
from typing import Any, Iterable

from backend.models.dut import DUT
from backend.models.station import Station


class DUTManager:
    def __init__(self, station: Station):
        self._station = station
        self._lock = RLock()

    @property
    def station(self) -> Station:
        return self._station

    @property
    def dut_count(self) -> int:
        return self._station.dut_count

    def all(self) -> list[DUT]:
        with self._lock:
            return list(self._station.duts)

    def get(self, slot_id: int) -> DUT:
        return self._station.get_dut(slot_id)

    def get_many(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> list[DUT]:
        if slot_ids is None:
            return self.all()

        unique_slots: list[int] = []

        for slot_id in slot_ids:
            normalized = int(slot_id)

            if normalized not in unique_slots:
                unique_slots.append(normalized)

        return [self.get(slot_id) for slot_id in unique_slots]

    def configure_slots(self, dut_count: int) -> list[DUT]:
        dut_count = int(dut_count)

        if not 1 <= dut_count <= 10:
            raise ValueError(
                "DUT count must be between 1 and 10."
            )

        with self._lock:
            if any(dut.busy for dut in self._station.duts):
                raise RuntimeError(
                    "DUT slots cannot be changed while execution is running."
                )

            self._station.dut_count = dut_count
            self._station.create_duts()

            return list(self._station.duts)

    def set_identity(
        self,
        slot_id: int,
        serial: str,
        *,
        model: str = "",
        batch: str = "",
        mac: str = "",
    ) -> DUT:
        serial = str(serial or "").strip()

        if not serial:
            raise ValueError(
                f"Serial number is required for DUT slot {slot_id}."
            )

        with self._lock:
            duplicate = self.find_by_serial(serial)

            if duplicate is not None and duplicate.slot_id != int(slot_id):
                raise ValueError(
                    f"Serial number '{serial}' is already assigned "
                    f"to DUT slot {duplicate.slot_id}."
                )

            dut = self.get(slot_id)

            if dut.busy:
                raise RuntimeError(
                    f"DUT slot {slot_id} is currently running."
                )

            dut.set_identity(
                serial=serial,
                model=model,
                batch=batch,
                mac=mac,
            )

            dut.status = "READY"
            return dut

    def find_by_serial(self, serial: str) -> DUT | None:
        target = str(serial or "").strip().casefold()

        if not target:
            return None

        with self._lock:
            for dut in self._station.duts:
                if dut.serial.strip().casefold() == target:
                    return dut

        return None

    def ready(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> list[DUT]:
        return [
            dut
            for dut in self.get_many(slot_ids)
            if dut.status == "READY" and bool(dut.serial)
        ]

    def running(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> list[DUT]:
        return [
            dut
            for dut in self.get_many(slot_ids)
            if dut.busy
        ]

    def completed(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> list[DUT]:
        return [
            dut
            for dut in self.get_many(slot_ids)
            if dut.status in {
                "PASS",
                "FAIL",
                "ERROR",
                "ABORT",
            }
        ]

    def set_status(
        self,
        slot_id: int,
        status: str,
        *,
        progress: int | None = None,
        current_step: str | None = None,
    ) -> DUT:
        dut = self.get(slot_id)

        with self._lock:
            dut.status = str(status or "IDLE").strip().upper()

            if progress is not None:
                dut.progress = max(
                    0,
                    min(100, int(progress)),
                )

            if current_step is not None:
                dut.current_step = str(current_step)

            return dut

    def register_executor(
        self,
        slot_id: int,
        executor: Any,
    ) -> DUT:
        dut = self.get(slot_id)

        with self._lock:
            dut.executor = executor

        return dut

    def register_worker(
        self,
        slot_id: int,
        worker: Any,
    ) -> DUT:
        dut = self.get(slot_id)

        with self._lock:
            dut.worker = worker

        return dut

    def clear_runtime_references(
        self,
        slot_id: int,
    ) -> None:
        dut = self.get(slot_id)

        with self._lock:
            dut.executor = None
            dut.worker = None

    def reset(
        self,
        slot_id: int,
        *,
        clear_identity: bool = True,
    ) -> DUT:
        dut = self.get(slot_id)

        if dut.busy:
            raise RuntimeError(
                f"DUT slot {slot_id} cannot be reset while running."
            )

        with self._lock:
            dut.reset(clear_identity=clear_identity)

        return dut

    def reset_all(
        self,
        *,
        clear_identity: bool = True,
    ) -> None:
        busy_slots = [
            dut.slot_id
            for dut in self._station.duts
            if dut.busy
        ]

        if busy_slots:
            raise RuntimeError(
                "Cannot reset DUT slots while execution is running: "
                + ", ".join(str(slot) for slot in busy_slots)
            )

        with self._lock:
            self._station.reset_all_duts(
                clear_identity=clear_identity
            )

    def snapshot(self) -> list[dict[str, Any]]:
        with self._lock:
            return [
                {
                    "slot_id": dut.slot_id,
                    "serial": dut.serial,
                    "model": dut.model,
                    "batch": dut.batch,
                    "mac": dut.mac,
                    "status": dut.status,
                    "progress": dut.progress,
                    "current_step": dut.current_step,
                    "overall_result": dut.overall_result,
                    "busy": dut.busy,
                }
                for dut in self._station.duts
            ]
