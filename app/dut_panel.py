from __future__ import annotations

from typing import Any

from backend.execution.state_machine import (
    AppState,
    state_machine,
)

from backend.execution.test_context import (
    test_context,
)

from backend.logging.logger import (
    log,
    set_serial_number,
)

from backend.station.station_manager import (
    StationManager,
)


class DUTManager:
    """
    UI-side DUT helper.

    The backend StationManager owns the real DUT objects.

    This class keeps the existing MainWindow / ControlPanel
    interface compatible while migrating the application
    to multi-DUT support.
    """

    def __init__(
        self,
        window,
        station_manager: StationManager,
    ):

        self.window = window

        self.station_manager = (
            station_manager
        )

    # ---------------------------------------------------------
    # Single DUT compatibility
    # ---------------------------------------------------------

    def dut_check(
        self,
        slot_id: int = 1,
    ) -> bool:

        try:

            if not self._operator_ready():

                log(
                    "ERROR",
                    "Please Fill the Operator "
                    "Details Correct!",
                )

                return False

            serial = (
                self.window
                .txt_serial_number
                .text()
                .strip()
            )

            if not serial:

                log(
                    "ERROR",
                    "INVALID SERIAL NUMBER.",
                )

                return False

            model = (
                self.window
                .txt_model
                .text()
                .strip()
            )

            batch = (
                self.window
                .txt_batch
                .text()
                .strip()
            )

            set_serial_number(
                serial
            )

            dut = (
                self.station_manager
                .set_dut_identity(
                    slot_id=slot_id,
                    serial=serial,
                    model=model,
                    batch=batch,
                )
            )

            test_context.dut.serial = (
                serial
            )

            test_context.dut.model = (
                model
            )

            test_context.dut.batch = (
                batch
            )

            test_context.slot = dut

            self._lock_single_dut_fields()

            state_machine.change_state(
                AppState.DUT_READY
            )

            log(
                "INFO",
                f"DUT {slot_id} Serial Number : "
                f"{serial}",
            )

            return True

        except Exception as error:

            log(
                "ERROR",
                f"INVALID SERIAL NUMBER. "
                f"{error}",
            )

            return False

    # ---------------------------------------------------------
    # Assign any slot
    # ---------------------------------------------------------

    def assign_slot(
        self,
        slot_id: int,
        serial: str,
        model: str = "",
        batch: str = "",
        mac: str = "",
    ):

        return (
            self.station_manager
            .set_dut_identity(
                slot_id=slot_id,
                serial=serial,
                model=model,
                batch=batch,
                mac=mac,
            )
        )

    # ---------------------------------------------------------
    # Helpers
    # ---------------------------------------------------------

    def _operator_ready(
        self,
    ) -> bool:

        try:

            return bool(
                self.window
                .lbl_op_id
                .text()
                .strip()
            )

        except AttributeError:

            return bool(
                test_context
                .operator
                .id
            )

    def _lock_single_dut_fields(
        self,
    ) -> None:

        for name in (
            "txt_model",
            "txt_batch",
            "txt_serial_number",
        ):

            widget = getattr(
                self.window,
                name,
                None,
            )

            if widget is not None:

                widget.setEnabled(
                    False
                )