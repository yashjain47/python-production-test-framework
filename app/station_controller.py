from __future__ import annotations

from typing import Any, Iterable

from PyQt5.QtCore import QObject, QThread, pyqtSignal

from app.messagebox import MessageBox
from backend.execution.execution_service import (
    ExecutionService,
)
from backend.execution.context_models import (
    OperatorContext,
)
from backend.logging.logger import (
    log,
    log_error,
    log_info,
)
from backend.station.station_manager import (
    StationManager,
)
from backend.workers.test_worker import (
    TestWorker,
)
from communication.signals import signals


class StationController(QObject):

    execution_started = pyqtSignal()
    execution_finished = pyqtSignal(object)

    def __init__(
        self,
        window,
        station_manager: StationManager,
    ):
        super().__init__()

        self.window = window

        self.station_manager = (
            station_manager
        )

        self.thread: QThread | None = None

        self.worker: TestWorker | None = None

        self._connect_signals()

    # ---------------------------------------------------------
    # Signal connections
    # ---------------------------------------------------------

    def _connect_signals(self):

        signals.start_test.connect(
            self.start_test
        )

        signals.stop_test.connect(
            self.stop_test
        )

        signals.reset_test.connect(
            self.reset_test
        )

        signals.start_slots.connect(
            self.start_slots
        )

        signals.pause_slots.connect(
            self.pause_slots
        )

        signals.resume_slots.connect(
            self.resume_slots
        )

        signals.stop_slots.connect(
            self.stop_slots
        )

        signals.abort_slots.connect(
            self.abort_slots
        )

    # ---------------------------------------------------------
    # Operator
    # ---------------------------------------------------------

    def set_operator(
        self,
        operator_id: str,
        operator_name: str = "",
        role: str = "OPERATOR",
    ):

        self.station_manager.set_operator(
            operator_id=operator_id,
            operator_name=operator_name,
            role=role,
        )

        signals.operator_logged_in.emit(
            {
                "id": operator_id,
                "name": operator_name,
                "role": role,
            }
        )

    # ---------------------------------------------------------
    # DUT
    # ---------------------------------------------------------

    def set_dut(
        self,
        slot_id: int,
        serial: str,
        model: str = "",
        batch: str = "",
        mac: str = "",
    ):

        return self.station_manager.set_dut_identity(
            slot_id=slot_id,
            serial=serial,
            model=model,
            batch=batch,
            mac=mac,
        )

    def clear_dut(
        self,
        slot_id: int,
    ):

        return self.station_manager.clear_dut(
            slot_id
        )

    # ---------------------------------------------------------
    # Start
    # ---------------------------------------------------------

    def start_test(
        self,
    ):

        ready_slots = (
            self.station_manager
            .dut_manager
            .ready()
        )

        if not ready_slots:

            MessageBox.warning(
                self.window,
                "Start Test",
                "No DUT is ready for testing.",
            )

            return

        slot_ids = [
            dut.slot_id
            for dut in ready_slots
        ]

        self.start_slots(
            slot_ids
        )

    def start_slots(
        self,
        slot_ids: Iterable[int] | None = None,
    ):

        if self.worker is not None:
            if self.worker.running:

                MessageBox.warning(
                    self.window,
                    "Test Running",
                    "Test execution is already running.",
                )

                return

        if slot_ids is None:

            slot_ids = (
                self.station_manager
                .dut_manager
                .ready()
            )

            slot_ids = [
                dut.slot_id
                for dut in slot_ids
            ]

        slot_ids = list(
            slot_ids
        )

        if not slot_ids:

            MessageBox.warning(
                self.window,
                "Start Test",
                "No DUT slots selected.",
            )

            return

        self._start_worker(
            slot_ids
        )

    # ---------------------------------------------------------
    # Worker
    # ---------------------------------------------------------

    def _start_worker(
        self,
        slot_ids: list[int],
    ):

        self.thread = QThread()

        self.worker = TestWorker(
            station_manager=(
                self.station_manager
            ),
            slot_ids=slot_ids,
        )

        self.worker.moveToThread(
            self.thread
        )

        self.thread.started.connect(
            self.worker.run
        )

        self.worker.finished.connect(
            self.thread.quit
        )

        self.worker.finished.connect(
            self._worker_finished
        )

        self.worker.error.connect(
            self._worker_error
        )

        self.thread.finished.connect(
            self._thread_finished
        )

        self.execution_started.emit()

        log_info(
            "Production test execution started."
        )

        self.thread.start()

    def _worker_finished(
        self,
        result,
    ):

        self.execution_finished.emit(
            result
        )

    def _worker_error(
        self,
        error: str,
    ):

        log_error(
            f"Station execution error: {error}"
        )

        MessageBox.error(
            self.window,
            "Execution Error",
            error,
        )

    def _thread_finished(
        self,
    ):

        if self.worker is not None:

            self.worker.deleteLater()

        if self.thread is not None:

            self.thread.deleteLater()

        self.worker = None

        self.thread = None

        log_info(
            "Production test execution thread finished."
        )

    # ---------------------------------------------------------
    # Stop / Pause / Resume
    # ---------------------------------------------------------

    def stop_test(
        self,
    ):

        if self.worker is None:
            return

        self.worker.stop()

    def pause_test(
        self,
    ):

        if self.worker is None:
            return

        self.worker.pause()

    def resume_test(
        self,
    ):

        if self.worker is None:
            return

        self.worker.resume()

    def reset_test(
        self,
    ):

        if self.worker is not None:
            if self.worker.running:

                MessageBox.warning(
                    self.window,
                    "Reset",
                    "Cannot reset while testing is running.",
                )

                return

        try:

            self.station_manager.reset_slots()

            log_info(
                "All DUT slots have been reset."
            )

        except Exception as error:

            log_error(
                f"Reset failed: {error}"
            )

            MessageBox.error(
                self.window,
                "Reset Error",
                str(error),
            )

    # ---------------------------------------------------------
    # Multi-DUT controls
    # ---------------------------------------------------------

    def pause_slots(
        self,
        slot_ids: Iterable[int] | None,
    ):

        self.station_manager.pause_slots(
            slot_ids
        )

    def resume_slots(
        self,
        slot_ids: Iterable[int] | None,
    ):

        self.station_manager.resume_slots(
            slot_ids
        )

    def stop_slots(
        self,
        slot_ids: Iterable[int] | None,
    ):

        self.station_manager.stop_slots(
            slot_ids
        )

    def abort_slots(
        self,
        slot_ids: Iterable[int] | None,
    ):

        self.station_manager.abort_slots(
            slot_ids
        )

    # ---------------------------------------------------------
    # Shutdown
    # ---------------------------------------------------------

    def shutdown(
        self,
    ):

        if self.worker is not None:

            if self.worker.running:

                self.station_manager.abort_slots()

        if self.thread is not None:

            self.thread.quit()

            self.thread.wait(
                3000
            )