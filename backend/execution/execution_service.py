from __future__ import annotations

from typing import Any, Callable, Iterable, Mapping

from backend.execution.execution_engine import ExecutionEngine
from backend.execution.context_models import OperatorContext
from backend.managers.dut_manager import DUTManager
from backend.models.station import Station
from backend.station.execution_mode import ExecutionMode


class ExecutionService:
    """
    Application-level execution facade.

    UI/controllers should use this class instead of talking directly
    to ExecutionEngine.
    """

    def __init__(
        self,
        station: Station,
        dut_manager: DUTManager,
        *,
        operator: OperatorContext | None = None,
        instruments: Any = None,
        event_callback: Callable[
            [str, dict[str, Any]],
            None,
        ]
        | None = None,
    ):
        self.station = station
        self.dut_manager = dut_manager

        self.operator = operator
        self.instruments = instruments
        self.event_callback = event_callback

        self.engine = ExecutionEngine(
            station=station,
            dut_manager=dut_manager,
            operator=operator,
            instruments=instruments,
            event_callback=event_callback,
        )

    @property
    def running(self) -> bool:
        return self.engine.running

    @property
    def execution_mode(self) -> ExecutionMode:
        return self.station.execution_mode

    def start(
        self,
        steps: Iterable[Any],
        registry: Mapping[str, Callable[..., Any]] | Any,
        slot_ids: Iterable[int] | None = None,
    ) -> dict[int, list[Any]]:
        return self.engine.run(
            plans=steps,
            registry=registry,
            slot_ids=slot_ids,
        )

    def pause(
        self,
        slot_id: int | None = None,
    ) -> None:
        self.engine.pause(
            slot_id
        )

    def resume(
        self,
        slot_id: int | None = None,
    ) -> None:
        self.engine.resume(
            slot_id
        )

    def stop(
        self,
        slot_id: int | None = None,
    ) -> None:
        self.engine.stop(
            slot_id
        )

    def abort(
        self,
        slot_id: int | None = None,
    ) -> None:
        self.engine.abort(
            slot_id
        )

    def pause_all(self) -> None:
        self.engine.pause()

    def resume_all(self) -> None:
        self.engine.resume()

    def stop_all(self) -> None:
        self.engine.stop()

    def abort_all(self) -> None:
        self.engine.abort()

    def active_slots(self) -> list[int]:
        return [
            dut.slot_id
            for dut in self.dut_manager.running()
        ]

    def ready_slots(self) -> list[int]:
        return [
            dut.slot_id
            for dut in self.dut_manager.ready()
        ]

    def completed_slots(self) -> list[int]:
        return [
            dut.slot_id
            for dut in self.dut_manager.completed()
        ]