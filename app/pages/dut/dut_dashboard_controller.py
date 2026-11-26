from __future__ import annotations

from typing import Iterable

from PyQt5.QtCore import QObject

from app.messagebox import MessageBox
from backend.logging.logger import (
    log_error,
    log_info,
)
from backend.station.station_manager import (
    StationManager,
)
from communication.signals import signals


class DutDashboardController(QObject):
    """
    Controller for the multi-DUT dashboard.

    Responsibilities:
        - Start ready DUTs
        - Stop DUTs
        - Pause / Resume DUTs
        - Reset DUTs
        - Handle DUT selection
    """

    def __init__(
        self,
        window,
        station_manager: StationManager,
    ):
        super().__init__(
            window
        )

        self.window = window

        self.station_manager = (
            station_manager
        )

        self._connect_signals()

    # ---------------------------------------------------------
    # Signals
    # ---------------------------------------------------------

    def _connect_signals(
        self,
    ) -> None:

        signals.start_test.connect(
            self.start_ready_duts
        )

        signals.stop_test.connect(
            self.stop_all
        )

        signals.reset_test.connect(
            self.reset_all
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
    # Start
    # ---------------------------------------------------------

    def start_ready_duts(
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

        if not slot_ids:

            MessageBox.warning(
                self.window,
                "Start Test",
                "No DUT is ready for execution.",
            )

            return

        self.start_slots(
            slot_ids
        )

    def start_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        try:

            if slot_ids is None:

                ready_duts = (
                    self.station_manager
                    .dut_manager
                    .ready()
                )

                slot_ids = [
                    dut.slot_id
                    for dut in ready_duts
                ]

            slot_ids = [
                int(slot_id)
                for slot_id in slot_ids
            ]

            if not slot_ids:

                MessageBox.warning(
                    self.window,
                    "Start Test",
                    "No DUT slots selected.",
                )

                return

            log_info(
                "Starting test execution for "
                f"DUT slots: {slot_ids}"
            )

            self.station_manager.start_slots(
                slot_ids
            )

        except Exception as error:

            log_error(
                f"Failed to start DUT execution: "
                f"{error}"
            )

            MessageBox.error(
                self.window,
                "Execution Error",
                str(error),
            )

    # ---------------------------------------------------------
    # Pause
    # ---------------------------------------------------------

    def pause_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        try:

            self.station_manager.pause_slots(
                slot_ids
            )

        except Exception as error:

            log_error(
                f"Failed to pause DUT execution: "
                f"{error}"
            )

    # ---------------------------------------------------------
    # Resume
    # ---------------------------------------------------------

    def resume_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        try:

            self.station_manager.resume_slots(
                slot_ids
            )

        except Exception as error:

            log_error(
                f"Failed to resume DUT execution: "
                f"{error}"
            )

    # ---------------------------------------------------------
    # Stop
    # ---------------------------------------------------------

    def stop_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        try:

            self.station_manager.stop_slots(
                slot_ids
            )

        except Exception as error:

            log_error(
                f"Failed to stop DUT execution: "
                f"{error}"
            )

    def stop_all(
        self,
    ) -> None:

        self.stop_slots(
            None
        )

    # ---------------------------------------------------------
    # Abort
    # ---------------------------------------------------------

    def abort_slots(
        self,
        slot_ids: Iterable[int] | None,
    ) -> None:

        try:

            self.station_manager.abort_slots(
                slot_ids
            )

        except Exception as error:

            log_error(
                f"Failed to abort DUT execution: "
                f"{error}"
            )

    # ---------------------------------------------------------
    # Reset
    # ---------------------------------------------------------

    def reset_all(
        self,
    ) -> None:

        try:

            self.station_manager.reset_slots()

            log_info(
                "All DUT slots reset successfully."
            )

        except Exception as error:

            log_error(
                f"Failed to reset DUT slots: "
                f"{error}"
            )

            MessageBox.error(
                self.window,
                "Reset Error",
                str(error),
            )

    def reset_slot(
        self,
        slot_id: int,
    ) -> None:

        try:

            self.station_manager.reset_slots(
                [
                    int(slot_id)
                ]
            )

        except Exception as error:

            log_error(
                f"Failed to reset DUT "
                f"{slot_id}: {error}"
            )

            MessageBox.error(
                self.window,
                "Reset Error",
                str(error),
            )

    # ---------------------------------------------------------
    # DUT identity
    # ---------------------------------------------------------

    def assign_serial(
        self,
        slot_id: int,
        serial: str,
        model: str = "",
        batch: str = "",
        mac: str = "",
    ) -> None:

        try:

            self.station_manager.set_dut_identity(
                slot_id=slot_id,
                serial=serial,
                model=model,
                batch=batch,
                mac=mac,
            )

            log_info(
                f"DUT {slot_id} assigned "
                f"Serial: {serial}"
            )

        except Exception as error:

            log_error(
                f"Failed to assign DUT "
                f"{slot_id}: {error}"
            )

            MessageBox.error(
                self.window,
                "DUT Error",
                str(error),
            )

    # ---------------------------------------------------------
    # Shutdown
    # ---------------------------------------------------------

    def shutdown(
        self,
    ) -> None:

        try:

            self.station_manager.abort_slots()

        except Exception as error:

            log_error(
                f"Shutdown error: {error}"
            )