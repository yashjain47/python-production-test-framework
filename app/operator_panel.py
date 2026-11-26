from __future__ import annotations

from PyQt5.QtWidgets import (
    QInputDialog,
)

from backend.execution.state_machine import (
    AppState,
    state_machine,
)

from backend.execution.test_context import (
    test_context,
)

from backend.logging.logger import (
    log,
)

from backend.station.station_manager import (
    StationManager,
)

from communication.signals import (
    signals,
)


class OperatorManager:
    """
    Operator authentication and station operator context.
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

    def scan(
        self,
    ) -> None:

        try:

            operator_data, ok = (
                QInputDialog.getText(
                    self.window,
                    "Operator Panel",
                    (
                        "Please Scan the "
                        "Employee/Operator "
                        "ID Card."
                    ),
                )
            )

            if not ok:

                return

            operator_data = (
                str(
                    operator_data
                    or ""
                )
                .strip()
            )

            log(
                "INFO",
                (
                    "Operator Details : "
                    f"{operator_data}"
                ),
            )

            if not operator_data:

                log(
                    "ERROR",
                    "Unable to Scan the "
                    "Operator ID.",
                )

                return

            if (
                "VVDN"
                not in operator_data.upper()
            ):

                log(
                    "ERROR",
                    (
                        "Unable to Fetch the "
                        "Operator Details."
                    ),
                )

                return

            upper_data = (
                operator_data.upper()
            )

            operator_name = (
                upper_data
                .split(
                    "VVDN",
                    1,
                )[0]
                .strip()
            )

            operator_id = (
                upper_data
                .split(
                    "VVDN",
                    1,
                )[-1]
                .strip()
            )

            full_operator_id = (
                f"VVDN{operator_id}"
            )

            self.window.lbl_op_id.setText(
                full_operator_id
            )

            self.window.lbl_op_name.setText(
                operator_name
            )

            self.window.lbl_op_id.setEnabled(
                False
            )

            self.window.lbl_op_name.setEnabled(
                False
            )

            self.window.btn_scan.setEnabled(
                False
            )

            self.station_manager.set_operator(
                operator_id=(
                    full_operator_id
                ),
                operator_name=(
                    operator_name
                ),
                role="OPERATOR",
            )

            test_context.operator.id = (
                full_operator_id
            )

            test_context.operator.name = (
                operator_name
            )

            state_machine.change_state(
                AppState.OPERATOR_READY
            )

            signals.operator_logged_in.emit(
                {
                    "id":
                        full_operator_id,

                    "name":
                        operator_name,

                    "role":
                        "OPERATOR",
                }
            )

        except Exception as error:

            log(
                "ERROR",
                "Unable to Scan the "
                "Operator ID.",
            )

            log(
                "ERROR",
                f"Error : {error}",
            )