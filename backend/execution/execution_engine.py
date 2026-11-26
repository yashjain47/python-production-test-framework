from __future__ import annotations

from concurrent.futures import (
    Future,
    ThreadPoolExecutor,
    as_completed,
)
from threading import RLock
from typing import Any, Callable, Iterable, Mapping

from backend.execution.context_models import OperatorContext
from backend.execution.executor import Executor
from backend.execution.test_result import TestResult
from backend.managers.dut_manager import DUTManager
from backend.models.station import Station
from backend.station.execution_mode import ExecutionMode


class ExecutionEngine:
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

        self._lock = RLock()
        self._executors: dict[int, Executor] = {}
        self._running = False

    @property
    def running(self) -> bool:
        return self._running

    @property
    def executors(self) -> dict[int, Executor]:
        with self._lock:
            return dict(self._executors)

    def run(
        self,
        plans: Iterable[Any] | Mapping[int, Iterable[Any]],
        registry: Mapping[str, Callable[..., Any]] | Any,
        *,
        slot_ids: Iterable[int] | None = None,
    ) -> dict[int, list[TestResult]]:
        with self._lock:
            if self._running:
                raise RuntimeError(
                    "Execution engine is already running."
                )

            selected_duts = self.dut_manager.get_many(slot_ids)

            if not selected_duts:
                raise RuntimeError(
                    "No DUT slots were selected for execution."
                )

            not_ready = [
                dut.slot_id
                for dut in selected_duts
                if not dut.serial
            ]

            if not_ready:
                raise RuntimeError(
                    "Serial number is missing for DUT slots: "
                    + ", ".join(
                        str(slot)
                        for slot in not_ready
                    )
                )

            self._running = True
            self._executors.clear()

        self._notify(
            "engine_started",
            {
                "execution_mode": (
                    self.station.execution_mode.value
                ),
                "slot_ids": [
                    dut.slot_id
                    for dut in selected_duts
                ],
            },
        )

        try:
            for dut in selected_duts:
                executor = Executor(
                    dut=dut,
                    station=self.station,
                    operator=self.operator,
                    instruments=self.instruments,
                    event_callback=self._forward_event,
                )

                self._executors[dut.slot_id] = executor

                self.dut_manager.register_executor(
                    dut.slot_id,
                    executor,
                )

            if (
                self.station.execution_mode
                == ExecutionMode.PARALLEL
                and len(selected_duts) > 1
            ):
                results = self._run_parallel(
                    selected_duts=selected_duts,
                    plans=plans,
                    registry=registry,
                )
            else:
                results = self._run_series(
                    selected_duts=selected_duts,
                    plans=plans,
                    registry=registry,
                )

            return results

        finally:
            for slot_id in list(
                self._executors
            ):
                self.dut_manager.clear_runtime_references(
                    slot_id
                )

            self._running = False

            self._notify(
                "engine_finished",
                {
                    "slot_results": {
                        slot_id: (
                            self.dut_manager
                            .get(slot_id)
                            .overall_result
                        )
                        for slot_id in self._executors
                    }
                },
            )

    def _run_series(
        self,
        *,
        selected_duts: list[Any],
        plans: Iterable[Any] | Mapping[int, Iterable[Any]],
        registry: Mapping[str, Callable[..., Any]] | Any,
    ) -> dict[int, list[TestResult]]:
        results: dict[int, list[TestResult]] = {}

        for dut in selected_duts:
            executor = self._executors[dut.slot_id]

            slot_plan = self._plan_for_slot(
                plans,
                dut.slot_id,
            )

            try:
                results[dut.slot_id] = (
                    executor.execute_plan(
                        slot_plan,
                        registry,
                    )
                )
            except Exception as exc:
                results[dut.slot_id] = []

                self._notify(
                    "slot_error",
                    {
                        "slot_id": dut.slot_id,
                        "error": str(exc),
                    },
                )

        return results

    def _run_parallel(
        self,
        *,
        selected_duts: list[Any],
        plans: Iterable[Any] | Mapping[int, Iterable[Any]],
        registry: Mapping[str, Callable[..., Any]] | Any,
    ) -> dict[int, list[TestResult]]:
        results: dict[int, list[TestResult]] = {}

        with ThreadPoolExecutor(
            max_workers=len(selected_duts),
            thread_name_prefix="dut-execution",
        ) as pool:
            futures: dict[
                Future[list[TestResult]],
                int,
            ] = {}

            for dut in selected_duts:
                executor = self._executors[
                    dut.slot_id
                ]

                slot_plan = self._plan_for_slot(
                    plans,
                    dut.slot_id,
                )

                future = pool.submit(
                    executor.execute_plan,
                    slot_plan,
                    registry,
                )

                futures[future] = dut.slot_id

            for future in as_completed(futures):
                slot_id = futures[future]

                try:
                    results[slot_id] = future.result()

                except Exception as exc:
                    results[slot_id] = []

                    self._notify(
                        "slot_error",
                        {
                            "slot_id": slot_id,
                            "error": str(exc),
                        },
                    )

        return results

    @staticmethod
    def _plan_for_slot(
        plans: Iterable[Any] | Mapping[int, Iterable[Any]],
        slot_id: int,
    ) -> list[Any]:
        if isinstance(plans, Mapping):
            slot_plan = plans.get(slot_id)

            if slot_plan is None:
                slot_plan = plans.get(str(slot_id))

            if slot_plan is None:
                slot_plan = plans.get("default")

            if slot_plan is None:
                raise KeyError(
                    f"No test plan is available for DUT slot {slot_id}."
                )

            return list(slot_plan)

        return list(plans)

    def pause(
        self,
        slot_id: int | None = None,
    ) -> None:
        for executor in self._selected_executors(
            slot_id
        ):
            executor.pause()

    def resume(
        self,
        slot_id: int | None = None,
    ) -> None:
        for executor in self._selected_executors(
            slot_id
        ):
            executor.resume()

    def stop(
        self,
        slot_id: int | None = None,
    ) -> None:
        for executor in self._selected_executors(
            slot_id
        ):
            executor.stop()

    def abort(
        self,
        slot_id: int | None = None,
    ) -> None:
        for executor in self._selected_executors(
            slot_id
        ):
            executor.abort()

    def _selected_executors(
        self,
        slot_id: int | None,
    ) -> list[Executor]:
        with self._lock:
            if slot_id is None:
                return list(
                    self._executors.values()
                )

            executor = self._executors.get(
                int(slot_id)
            )

            return (
                [executor]
                if executor is not None
                else []
            )

    def _forward_event(
        self,
        event_name: str,
        payload: dict[str, Any],
    ) -> None:
        self._notify(
            event_name,
            payload,
        )

    def _notify(
        self,
        event_name: str,
        payload: dict[str, Any],
    ) -> None:
        if self.event_callback is None:
            return

        try:
            self.event_callback(
                event_name,
                payload,
            )
        except Exception:
            pass
