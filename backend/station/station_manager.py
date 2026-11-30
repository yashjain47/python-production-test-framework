from pathlib import Path
from threading import RLock
from typing import Any, Iterable

from backend.models.dut import DUT
from backend.models.station import Station
from backend.managers.dut_manager import DUTManager
from backend.report.report_models import ReportData
from backend.execution.plan_loader import PlanLoader
from backend.station.execution_mode import ExecutionMode
from backend.report.report_manager import report_manager
from backend.config.config_manager import config_manager
from backend.execution.step_discovery import StepDiscovery
from backend.logging.slot_log_manager import SlotLogManager
from backend.execution.context_models import OperatorContext
from backend.logging.logger import get_logger, log, TEST_DIR
from backend.execution.execution_engine import ExecutionEngine

from communication.signals import signals
from instruments.common.instrument_manager import instrument_manager



logger = get_logger(__name__)


class StationManager:
    """
    Owns the production station, DUT slots and execution engine.
    """

    def __init__(self, station: Station | None = None, *, plan_path: str | Path | None = None):
        
        self._lock = RLock()

        if not config_manager.get("station"):
            config_manager.load()

        self.station = (station if station is not None else Station.from_config(config_manager.station()))

        if not self.station.duts:
            self.station.create_duts()

        self.dut_manager = DUTManager(self.station)

        self.plan_path = (
            Path(plan_path)
            if plan_path is not None
            else (
                Path(__file__)
                .resolve()
                .parents[2]
                / "testplans"
                / "production.json"
            )
        )

        self.plan_loader: PlanLoader | None = None
        self.engine: ExecutionEngine | None = None

        self.operator = OperatorContext()
        self.slot_log_manager = SlotLogManager(TEST_DIR)

        self._running = False
        self._selected_slots: list[int] = []

        self._apply_runtime_configuration()

    @property
    def running(self):
        return self._running

    @property
    def dut_count(self):
        """Configured number of DUT slots at this station."""
        return self.station.dut_count

    @property
    def execution_mode(self):
        return self.station.execution_mode

    @property
    def slots(self):
        return self.dut_manager.all()

    @property
    def selected_slots(self):
        return list(self._selected_slots)


    def slot(self, number: int):
        return self.dut_manager.get(int(number))

    def set_operator(self, operator_id: str, operator_name: str = "", role: str = "OPERATOR"):
        self.operator.id = str(operator_id or "").strip()
        self.operator.name = str(operator_name or "").strip()
        self.operator.role = str(role or "OPERATOR").strip().upper()

    def set_dut_identity(self, slot_id: int, serial: str, *, model: str = "", batch: str = "", mac: str = ""):
        
        dut = self.dut_manager.set_identity(
            slot_id=slot_id,
            serial=serial,
            model=model,
            batch=batch,
            mac=mac,
        )

        self._apply_runtime_configuration(
            slot_ids=[slot_id]
        )

        signals.dut_updated.emit(
            self._dut_payload(dut)
        )

        return dut

    def clear_dut(
        self,
        slot_id: int,
    ) -> DUT:
        dut = self.dut_manager.reset(
            slot_id,
            clear_identity=True,
        )

        signals.dut_reset.emit(
            self._dut_payload(dut)
        )

        return dut

    def start_slot(
        self,
        number: int,
    ) -> dict[int, list[Any]]:
        return self.start_slots(
            [int(number)]
        )

    def start_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> dict[int, list[Any]]:
        with self._lock:
            if self._running:
                raise RuntimeError(
                    "Station execution is already running."
                )

            self._sync_legacy_single_dut_context()

            selected_slots = self._resolve_slot_ids(
                slot_ids
            )

            if not selected_slots:
                raise RuntimeError(
                    "No ready DUT slots are available."
                )

            missing_serials = [
                slot_id
                for slot_id in selected_slots
                if not self.slot(slot_id).serial
            ]

            if missing_serials:
                raise RuntimeError(
                    "Serial number is missing for DUT slots: "
                    + ", ".join(
                        str(slot_id)
                        for slot_id in missing_serials
                    )
                )

            steps = self._load_steps()
            registry = self._create_registry(
                steps
            )

            self._selected_slots = selected_slots
            self._running = True

            self.engine = ExecutionEngine(
                station=self.station,
                dut_manager=self.dut_manager,
                operator=self.operator,
                instruments=instrument_manager,
                event_callback=self._handle_event,
            )

        signals.test_plan_loaded.emit(
            list(steps)
        )

        try:
            results = self.engine.run(
                plans=steps,
                registry=registry,
                slot_ids=selected_slots,
            )

            self._update_statistics(
                selected_slots
            )

            return results

        finally:
            with self._lock:
                self._running = False

            signals.todays_data.emit()

    def pause_slot(
        self,
        number: int,
    ) -> None:
        if self.engine is not None:
            self.engine.pause(
                int(number)
            )

    def resume_slot(
        self,
        number: int,
    ) -> None:
        if self.engine is not None:
            self.engine.resume(
                int(number)
            )

    def stop_slot(
        self,
        number: int,
    ) -> None:
        if self.engine is not None:
            self.engine.stop(
                int(number)
            )

    def abort_slot(
        self,
        number: int,
    ) -> None:
        if self.engine is not None:
            self.engine.abort(
                int(number)
            )

    def pause_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:
        if self.engine is None:
            return

        for slot_id in self._active_slot_ids(
            slot_ids
        ):
            self.engine.pause(slot_id)

    def resume_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:
        if self.engine is None:
            return

        for slot_id in self._active_slot_ids(
            slot_ids
        ):
            self.engine.resume(slot_id)

    def stop_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:
        if self.engine is None:
            return

        for slot_id in self._active_slot_ids(
            slot_ids
        ):
            self.engine.stop(slot_id)

    def abort_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:
        if self.engine is None:
            return

        for slot_id in self._active_slot_ids(
            slot_ids
        ):
            self.engine.abort(slot_id)

    def reset_slots(
        self,
        slot_ids: Iterable[int] | None = None,
        *,
        clear_identity: bool = True,
    ) -> None:
        selected = (
            self.dut_manager.get_many(slot_ids)
            if slot_ids is not None
            else self.dut_manager.all()
        )

        for dut in selected:
            if dut.busy:
                raise RuntimeError(
                    f"DUT slot {dut.slot_id} is running."
                )

        for dut in selected:
            dut.reset(
                clear_identity=clear_identity
            )

            signals.dut_reset.emit(
                self._dut_payload(dut)
            )

        self._apply_runtime_configuration(
            slot_ids=[
                dut.slot_id
                for dut in selected
            ]
        )

    def reload_configuration(self) -> None:
        if self._running:
            raise RuntimeError(
                "Configuration cannot be reloaded during execution."
            )

        config_manager.load()

        existing_duts = {
            dut.slot_id: dut
            for dut in self.station.duts
        }

        updated_station = Station.from_config(
            config_manager.station()
        )

        updated_station.duts = [
            existing_duts.get(
                slot_id,
                updated_station.get_dut(
                    slot_id
                ),
            )
            for slot_id in range(
                1,
                updated_station.dut_count + 1,
            )
        ]

        self.station = updated_station

        self.dut_manager = DUTManager(
            self.station
        )

        self._apply_runtime_configuration()

    def _load_steps(self) -> list[Any]:
        if not self.plan_path.exists():
            raise FileNotFoundError(
                f"Test plan not found: {self.plan_path}"
            )

        self.plan_loader = PlanLoader(
            self.plan_path
        )

        self.plan_loader.load()

        return self.plan_loader.enabled_steps()

    @staticmethod
    def _create_registry(
        steps: Iterable[Any],
    ) -> dict[str, Any]:
        registry: dict[str, Any] = {}

        for step in steps:
            function = StepDiscovery.load(
                step.name
            )

            registry[step.name] = function
            registry[
                step.name.casefold()
            ] = function

        return registry

    def _resolve_slot_ids(
        self,
        slot_ids: Iterable[int] | None,
    ) -> list[int]:
        if slot_ids is not None:
            selected = []

            for slot_id in slot_ids:
                normalized = int(slot_id)

                self.slot(normalized)

                if normalized not in selected:
                    selected.append(normalized)

            return selected

        ready_slots = [
            dut.slot_id
            for dut in self.dut_manager.ready()
        ]

        if ready_slots:
            return ready_slots

        if (
            self.station.dut_count == 1
            and self.slot(1).serial
        ):
            return [1]

        return []

    def _active_slot_ids(
        self,
        slot_ids: Iterable[int] | None,
    ) -> list[int]:
        if slot_ids is None:
            return list(
                self._selected_slots
            )

        return [
            int(slot_id)
            for slot_id in slot_ids
        ]

    def _apply_runtime_configuration(
        self,
        slot_ids: Iterable[int] | None = None,
    ) -> None:
        selected_duts = (
            self.dut_manager.get_many(slot_ids)
            if slot_ids is not None
            else self.dut_manager.all()
        )

        for dut in selected_duts:
            runtime = dut.runtime

            runtime.general = dict(
                config_manager.general()
            )

            runtime.station = dict(
                config_manager.station()
            )

            runtime.execution = dict(
                config_manager.test_execution()
            )

            runtime.limits = dict(
                config_manager.limits()
            )

            runtime.firmware = dict(
                config_manager.firmware()
            )

            runtime.instruments = dict(
                config_manager.instruments()
            )

            runtime.server = dict(
                config_manager.server()
            )

            runtime.report = dict(
                config_manager.reports()
            )

            runtime.dut = dut
            runtime.operator = self.operator

    def _sync_legacy_single_dut_context(
        self,
    ) -> None:
        """
        Keeps the existing single-DUT UI working until the multi-DUT UI
        migration is completed.
        """

        try:
            from backend.execution.test_context import (
                test_context,
            )
        except ImportError:
            return

        legacy_dut = test_context.dut

        if (
            self.station.dut_count >= 1
            and legacy_dut.serial
        ):
            dut = self.slot(1)

            if not dut.busy:
                dut.set_identity(
                    serial=legacy_dut.serial,
                    model=legacy_dut.model,
                    batch=legacy_dut.batch,
                    mac=getattr(
                        legacy_dut,
                        "mac",
                        "",
                    ),
                )

                dut.status = "READY"

        legacy_operator = test_context.operator

        if legacy_operator.id:
            self.set_operator(
                operator_id=legacy_operator.id,
                operator_name=legacy_operator.name,
                role=getattr(
                    legacy_operator,
                    "role",
                    "OPERATOR",
                ),
            )

    def _update_statistics(
        self,
        slot_ids: Iterable[int],
    ) -> None:
        for slot_id in slot_ids:
            dut = self.slot(slot_id)

            if dut.overall_result:
                self.station.record_result(
                    dut.overall_result
                )

        config_manager.save(
            "station",
            self.station.statistics_payload(),
        )


    def _write_testcase_logs(
        self,
        slot_id: int,
        result: dict[str, Any],
    ) -> None:
        """
        Forward testcase logs to:
        1. Per-DUT live log viewer signal
        2. Per-DUT persistent log file

        This method is called from execution events.
        """

        if not isinstance(result, dict):
            return

        slot_id = int(slot_id)

        try:
            dut = self.slot(slot_id)
            serial = dut.serial or ""
        except (TypeError, ValueError, IndexError):
            serial = ""

        test_name = str(
            result.get("test_name", "TEST")
        )

        test_status = str(
            result.get("test_result", "UNKNOWN")
        ).upper()

        attempt = int(
            result.get("attempt", 1) or 1
        )

        test_logs = result.get("test_log") or []

        if isinstance(test_logs, str):
            test_logs = [test_logs]

        # Every testcase-generated message.
        for message in test_logs:
            message = str(message)

            self.slot_log_manager.write(
                slot_id=slot_id,
                serial=serial,
                test_name=test_name,
                attempt=attempt,
                level="INFO",
                message=message,
            )

            signals.slot_log.emit(
                {
                    "slot_id": slot_id,
                    "serial": serial,
                    "test_name": test_name,
                    "attempt": attempt,
                    "level": "INFO",
                    "message": (
                        f"{test_name} | "
                        f"Attempt {attempt} | "
                        f"{message}"
                    ),
                }
            )

        # Log actual/reference values if provided.
        actual_value = result.get("actual_value")
        reference_value = result.get("reference_value")

        if actual_value is not None:
            self._emit_testcase_log(
                slot_id=slot_id,
                serial=serial,
                test_name=test_name,
                attempt=attempt,
                level="INFO",
                message=f"Actual value: {actual_value}",
            )

        if reference_value is not None:
            self._emit_testcase_log(
                slot_id=slot_id,
                serial=serial,
                test_name=test_name,
                attempt=attempt,
                level="INFO",
                message=f"Reference value: {reference_value}",
            )

        # Error message should be visible even if the testcase
        # did not add it to test_log.
        error_message = result.get("error_message")

        if error_message:
            self._emit_testcase_log(
                slot_id=slot_id,
                serial=serial,
                test_name=test_name,
                attempt=attempt,
                level="ERROR",
                message=str(error_message),
            )

        # Always write a final result summary for this attempt.
        self._emit_testcase_log(
            slot_id=slot_id,
            serial=serial,
            test_name=test_name,
            attempt=attempt,
            level=test_status,
            message=f"Test result: {test_status}",
        )

    def _emit_testcase_log(
        self,
        *,
        slot_id: int,
        serial: str,
        test_name: str,
        attempt: int,
        level: str,
        message: str,
    ) -> None:
        """
        Write one testcase message to the per-DUT file
        and emit it to the per-DUT live log viewer.
        """

        self.slot_log_manager.write(
            slot_id=slot_id,
            serial=serial,
            test_name=test_name,
            attempt=attempt,
            level=level,
            message=message,
        )

        signals.slot_log.emit(
            {
                "slot_id": slot_id,
                "serial": serial,
                "test_name": test_name,
                "attempt": attempt,
                "level": level,
                "message": (
                    f"{test_name} | "
                    f"Attempt {attempt} | "
                    f"{message}"
                ),
            }
        )

    
    def _generate_dut_report(self, slot_id: int):
        """
        Generate reports for one completed DUT.

        Report errors must not interrupt the test execution
        or station event processing.
        """

        try:

            dut = self.slot(slot_id)

            runtime = dut.runtime

            report = ReportData(
                station_id=str(config_manager.station_id()), 
                station_name=str(config_manager.station_name()),
                operator_id=str(getattr(self.operator, "id", "",) or ""),
                serial_number=dut.serial,
                model=dut.model,
                batch=dut.batch,

                overall_result=str(dut.overall_result or dut.status or "UNKNOWN"),

                start_time=runtime.start_time,
                end_time=runtime.end_time,
                execution_time=runtime.execution_time,

                test_results=list(dut.results),
                slot_id=dut.slot_id,
            )

            generated = report_manager.generate(report)

            if generated:
                log("INFO", f"DUT {slot_id}: {len(generated)} report file(s) generated.")

        except Exception as error:
            log("ERROR", f"DUT {slot_id}: Report generation failed: {error}")

    
    
    def _handle_event(self, event_name: str, payload: dict[str, Any],):
        event_payload = dict(payload)

        slot_id = event_payload.get("slot_id")

        if slot_id is not None:
            event_payload.setdefault("slot", slot_id)

        if event_name == "engine_started":
            signals.engine_started.emit(event_payload)

        elif event_name == "engine_finished":
            signals.engine_finished.emit(event_payload)

        elif event_name == "execution_started":
            signals.test_started.emit(event_payload)
            signals.status.emit({"slot": slot_id, "status": "RUNNING"})

        elif event_name == "execution_finished":
            
            if slot_id is not None:
                self._generate_dut_report(int(slot_id))
                
            signals.test_finished.emit(event_payload)
            signals.execution_finished.emit(event_payload)
            signals.final_status.emit(
                {
                    "slot": slot_id,
                    "status": event_payload.get(
                        "overall_result",
                        event_payload.get(
                            "status",
                            "",
                        ),
                    ),
                }
            )

            signals.runtime.emit({"slot": slot_id, "runtime": event_payload.get("execution_time", "")})

        elif event_name == "step_started":
            signals.step_started.emit(event_payload)
            signals.current_step.emit(event_payload)

        elif event_name == "step_attempt":
            signals.step_attempt.emit(event_payload)

        elif event_name == "step_attempt_finished":
            # Log each attempt independently, including retries.
            result = event_payload.get("result")

            if isinstance(result, dict):
                self._write_testcase_logs(slot_id=slot_id, result=result)

            signals.step_attempt_finished.emit(event_payload)

        
        elif event_name == "step_finished":
            result = event_payload.get("result")

            # SKIP results may not have an attempt event.
            if (
                isinstance(result, dict)
                and str(
                    result.get("test_result", "")
                ).upper() == "SKIP"
            ):
                self._write_testcase_logs(
                    slot_id=slot_id,
                    result=result,
                )

            signals.step_finished.emit(
                event_payload
            )

            if result is not None:
                signals.test_result.emit(
                    result
                )


        elif event_name == "progress":
            signals.progress.emit(event_payload)

        elif event_name == "execution_paused":
            signals.execution_paused.emit(event_payload)

        elif event_name == "execution_resumed":
            signals.execution_resumed.emit(event_payload)

        elif event_name == "execution_stop_requested":
            signals.execution_stop_requested.emit(event_payload)

        elif event_name == "execution_abort_requested":
            signals.execution_abort_requested.emit(event_payload)

        elif event_name in {"slot_error", "execution_error"}:
            error = str(event_payload.get("error", "Unknown execution error."))

            logger.error(error)
            log("ERROR", error)

            signals.error.emit(error)
            signals.status.emit({"slot": slot_id, "status": "ERROR"})

    @staticmethod
    def _dut_payload(
        dut: DUT,
    ) -> dict[str, Any]:
        return {
            "slot": dut.slot_id,
            "slot_id": dut.slot_id,
            "serial": dut.serial,
            "model": dut.model,
            "batch": dut.batch,
            "mac": dut.mac,
            "status": dut.status,
            "progress": dut.progress,
            "current_step": dut.current_step,
            "overall_result": dut.overall_result,
        }