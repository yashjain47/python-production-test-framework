from __future__ import annotations

from typing import Iterable

from instruments.common.instrument_manager import (
    instrument_manager,
)

from backend.config.config_manager import (
    config_manager,
)

from backend.execution.state_machine import (
    AppState,
    state_machine,
)

from backend.logging.logger import (
    get_logger,
    log,
)

from backend.station.station_manager import (
    StationManager,
)

from backend.thread_manager import (
    thread_manager,
)

from backend.workers.test_worker import (
    TestWorker,
)

from communication.signals import (
    signals,
)


logger = get_logger(__name__)


class TestManager:
    """
    Application-level execution manager.

    Handles:
        - Worker creation
        - Series / Parallel execution selection
        - Pause / Resume
        - Stop / Abort
        - Worker lifecycle
    """

    WORKER_NAME = "production_test"

    def __init__(
        self,
        station_manager: StationManager,
    ):

        self.station_manager = (
            station_manager
        )

        self.worker: TestWorker | None = None

        self.pause_transition = False

        self._connect_signals()

    # ---------------------------------------------------------
    # Signals
    # ---------------------------------------------------------

    def _connect_signals(
        self,
    ) -> None:

        signals.start_test.connect(
            self.start_test
        )

        signals.start_slots.connect(
            self.start_slots
        )

        signals.stop_test.connect(
            self.stop_test
        )

        signals.stop_slots.connect(
            self.stop_slots
        )

        signals.reset_test.connect(
            self.reset_test
        )

        signals.pause_slots.connect(
            self.pause_slots
        )

        signals.resume_slots.connect(
            self.resume_slots
        )

        signals.abort_slots.connect(
            self.abort_slots
        )

    # ---------------------------------------------------------
    # Start all ready DUTs
    # ---------------------------------------------------------

    def start_test(
        self,
    ) -> None:

        ready_duts = (
            self.station_manager
            .dut_manager
            .ready()
        )

        slot_ids = [
            dut.slot_id
            for dut in ready_duts
        ]

        self.start_slots(
            slot_ids
        )

    # ---------------------------------------------------------
    # Start selected DUTs
    # ---------------------------------------------------------

    def start_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        if self.worker is not None:

            if self.worker.running:

                log(
                    "WARNING",
                    "Test Already Running",
                )

                return

        if slot_ids is None:

            ready_duts = (
                self.station_manager
                .dut_manager
                .ready()
            )

            slot_ids = [
                dut.slot_id
                for dut
                in ready_duts
            ]

        slot_ids = [
            int(slot_id)
            for slot_id in slot_ids
        ]

        if not slot_ids:

            log(
                "WARNING",
                "No DUT slots are ready.",
            )

            return

        try:

            instrument_manager.connect_all()

            log(
                "INFO",
                "Starting Test",
            )

            log(
                "INFO",
                "All instruments connected",
            )

            state_machine.change_state(
                AppState.RUNNING
            )

            self.worker = (
                TestWorker(
                    station_manager=(
                        self.station_manager
                    ),
                    slot_ids=slot_ids,
                )
            )

            self.worker.error.connect(
                signals.error.emit
            )

            self.worker.finished.connect(
                self.test_finished
            )

            thread_manager.start_worker(
                self.WORKER_NAME,
                self.worker,
            )

        except Exception as error:

            log(
                "ERROR",
                f"Unable to start test: "
                f"{error}",
            )

            signals.error.emit(
                str(error)
            )

    # ---------------------------------------------------------
    # Pause / Resume
    # ---------------------------------------------------------

    def stop_test(
        self,
    ) -> None:

        if self.worker is None:

            return

        if self.pause_transition:

            return

        self.pause_transition = True

        try:

            if (
                state_machine.current_state
                == AppState.RUNNING
            ):

                signals.status.emit(
                    {
                        "status": "PAUSED"
                    }
                )

                self.worker.pause()

                state_machine.change_state(
                    AppState.PAUSED
                )

            elif (
                state_machine.current_state
                == AppState.PAUSED
            ):

                signals.status.emit(
                    {
                        "status": "RUNNING"
                    }
                )

                self.worker.resume()

                state_machine.change_state(
                    AppState.RUNNING
                )

        finally:

            self.pause_transition = False

    def pause_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        if self.worker is None:

            return

        self.station_manager.pause_slots(
            slot_ids
        )

    def resume_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        if self.worker is None:

            return

        self.station_manager.resume_slots(
            slot_ids
        )

    # ---------------------------------------------------------
    # Stop
    # ---------------------------------------------------------

    def stop_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        if self.worker is None:

            return

        self.station_manager.stop_slots(
            slot_ids
        )

    # ---------------------------------------------------------
    # Abort
    # ---------------------------------------------------------

    def abort_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        if self.worker is None:

            return

        self.station_manager.abort_slots(
            slot_ids
        )

    # ---------------------------------------------------------
    # Reset
    # ---------------------------------------------------------

    def reset_test(
        self,
    ) -> None:

        if self.worker is not None:

            if self.worker.running:

                log(
                    "WARNING",
                    "Unable to reset while "
                    "test is running.",
                )

                return

        try:

            self.station_manager.reset_slots()

            state_machine.change_state(
                AppState.DUT_READY
            )

            signals.todays_data.emit()

        except Exception as error:

            log(
                "ERROR",
                f"Reset failed: {error}",
            )

    # ---------------------------------------------------------
    # Worker finished
    # ---------------------------------------------------------

    def test_finished(
        self,
    ) -> None:

        self.worker = None

        log(
            "INFO",
            "Test Finished",
        )

        state_machine.change_state(
            AppState.FINISHED
        )

        signals.todays_data.emit()

    # ---------------------------------------------------------
    # Shutdown
    # ---------------------------------------------------------

    def shutdown(
        self,
    ) -> None:

        if self.worker is None:

            return

        try:

            self.worker.abort()

        except Exception as error:

            log(
                "ERROR",
                f"Worker shutdown failed: "
                f"{error}",
            )

        finally:

            self.worker = None