from __future__ import annotations

from typing import Any

from PyQt5.QtCore import (
    pyqtSignal,
)

from PyQt5.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QProgressBar,
    QVBoxLayout,
)

from app.widgets.slot_status_chip import (
    SlotStatusChip,
)

from communication.signals import (
    signals,
)


class DutCard(QFrame):

    open_details = pyqtSignal(
        int
    )

    assign_requested = pyqtSignal(
        int
    )

    stop_requested = pyqtSignal(
        int
    )

    reset_requested = pyqtSignal(
        int
    )

    def __init__(
        self,
        slot_id: int,
        parent=None,
    ):

        super().__init__(
            parent
        )

        self.slot_id = int(
            slot_id
        )

        self._build_ui()

        self._connect_signals()

        self.update_view()

    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------

    def _build_ui(
        self,
    ) -> None:

        self.setMinimumSize(
            270,
            210,
        )

        self.main_layout = (
            QVBoxLayout(
                self
            )
        )

        self.main_layout.setContentsMargins(
            12,
            12,
            12,
            12,
        )

        self.main_layout.setSpacing(
            8
        )

        header = (
            QHBoxLayout()
        )

        self.lbl_slot = QLabel(
            f"DUT {self.slot_id}"
        )

        self.lbl_slot.setStyleSheet(
            """
            QLabel {
                font-size: 17px;
                font-weight: bold;
            }
            """
        )

        self.status_chip = (
            SlotStatusChip(
                "IDLE"
            )
        )

        header.addWidget(
            self.lbl_slot
        )

        header.addStretch()

        header.addWidget(
            self.status_chip
        )

        self.main_layout.addLayout(
            header
        )

        self.lbl_serial = QLabel(
            "Serial: -"
        )

        self.main_layout.addWidget(
            self.lbl_serial
        )

        self.lbl_current_test = QLabel(
            "Current Test: -"
        )

        self.main_layout.addWidget(
            self.lbl_current_test
        )

        self.progress_bar = (
            QProgressBar()
        )

        self.progress_bar.setRange(
            0,
            100,
        )

        self.progress_bar.setValue(
            0
        )

        self.main_layout.addWidget(
            self.progress_bar
        )

        buttons = (
            QHBoxLayout()
        )

        self.btn_assign = (
            QPushButton(
                "ASSIGN"
            )
        )

        self.btn_details = (
            QPushButton(
                "DETAILS"
            )
        )

        self.btn_stop = (
            QPushButton(
                "STOP"
            )
        )

        self.btn_reset = (
            QPushButton(
                "RESET"
            )
        )

        buttons.addWidget(
            self.btn_assign
        )

        buttons.addWidget(
            self.btn_details
        )

        buttons.addWidget(
            self.btn_stop
        )

        buttons.addWidget(
            self.btn_reset
        )

        self.main_layout.addLayout(
            buttons
        )

    # ---------------------------------------------------------
    # Signals
    # ---------------------------------------------------------

    def _connect_signals(
        self,
    ) -> None:

        self.btn_assign.clicked.connect(
            lambda:
            self.assign_requested.emit(
                self.slot_id
            )
        )

        self.btn_details.clicked.connect(
            lambda:
            self.open_details.emit(
                self.slot_id
            )
        )

        self.btn_stop.clicked.connect(
            lambda:
            self.stop_requested.emit(
                self.slot_id
            )
        )

        self.btn_reset.clicked.connect(
            lambda:
            self.reset_requested.emit(
                self.slot_id
            )
        )

        signals.dut_updated.connect(
            self._on_dut_updated
        )

        signals.dut_reset.connect(
            self._on_dut_reset
        )

        signals.status.connect(
            self._on_status
        )

        signals.progress.connect(
            self._on_progress
        )

        signals.current_step.connect(
            self._on_current_step
        )

        signals.execution_finished.connect(
            self._on_execution_finished
        )

    # ---------------------------------------------------------
    # Public
    # ---------------------------------------------------------

    def update_from_dut(
        self,
        dut: Any,
    ) -> None:

        slot_id = getattr(
            dut,
            "slot_id",
            getattr(
                dut,
                "slot",
                None,
            ),
        )

        if slot_id != self.slot_id:

            return

        self._apply_data(
            serial=getattr(
                dut,
                "serial",
                "",
            ),
            status=getattr(
                dut,
                "status",
                "IDLE",
            ),
            current_test=getattr(
                dut,
                "current_step",
                "",
            ),
            progress=getattr(
                dut,
                "progress",
                0,
            ),
        )

    def update_view(
        self,
    ) -> None:

        self._apply_data(
            serial="",
            status="IDLE",
            current_test="",
            progress=0,
        )

    # ---------------------------------------------------------
    # Data
    # ---------------------------------------------------------

    def _apply_data(
        self,
        *,
        serial: str,
        status: str,
        current_test: str,
        progress: int,
    ) -> None:

        status = str(
            status or "IDLE"
        ).upper()

        self.lbl_serial.setText(
            f"Serial: "
            f"{serial or '-'}"
        )

        self.lbl_current_test.setText(
            "Current Test: "
            f"{current_test or '-'}"
        )

        self.progress_bar.setValue(
            max(
                0,
                min(
                    100,
                    int(
                        progress or 0
                    ),
                ),
            )
        )

        self.status_chip.set_status(
            status
        )

        self.btn_assign.setEnabled(
            status
            in {
                "IDLE",
                "READY",
                "PASS",
                "FAIL",
                "ERROR",
                "ABORT",
            }
        )

        self.btn_stop.setEnabled(
            status
            in {
                "RUNNING",
                "PAUSED",
                "STOPPING",
            }
        )

        self.btn_reset.setEnabled(
            status
            not in {
                "RUNNING",
                "PAUSED",
                "STOPPING",
            }
        )

        self._apply_style(
            status
        )

    def _apply_style(
        self,
        status: str,
    ) -> None:

        background = {

            "IDLE":
                "#F5F5F5",

            "READY":
                "#E3F2FD",

            "RUNNING":
                "#FFF3E0",

            "PAUSED":
                "#F3E5F5",

            "PASS":
                "#E8F5E9",

            "FAIL":
                "#FFEBEE",

            "ERROR":
                "#FFCDD2",

            "ABORT":
                "#ECEFF1",

        }.get(
            status,
            "#F5F5F5",
        )

        self.setStyleSheet(
            f"""
            DutCard {{
                background-color: {background};
                border: 1px solid #BDBDBD;
                border-radius: 10px;
            }}

            QPushButton {{
                padding: 6px 8px;
                border-radius: 5px;
            }}
            """
        )

    # ---------------------------------------------------------
    # Matching
    # ---------------------------------------------------------

    def _matches(
        self,
        payload: Any,
    ) -> bool:

        if not isinstance(
            payload,
            dict,
        ):

            return False

        value = payload.get(
            "slot_id",
            payload.get(
                "slot"
            ),
        )

        try:

            return (
                int(value)
                == self.slot_id
            )

        except (
            TypeError,
            ValueError,
        ):

            return False

    # ---------------------------------------------------------
    # Signals
    # ---------------------------------------------------------

    def _on_dut_updated(
        self,
        payload: Any,
    ) -> None:

        if not self._matches(
            payload
        ):

            return

        self._apply_data(
            serial=payload.get(
                "serial",
                "",
            ),
            status=payload.get(
                "status",
                "IDLE",
            ),
            current_test=payload.get(
                "current_step",
                "",
            ),
            progress=payload.get(
                "progress",
                0,
            ),
        )

    def _on_dut_reset(
        self,
        payload: Any,
    ) -> None:

        if not self._matches(
            payload
        ):

            return

        self.update_view()

    def _on_status(
        self,
        payload: Any,
    ) -> None:

        if not self._matches(
            payload
        ):

            return

        self.status_chip.set_status(
            str(
                payload.get(
                    "status",
                    "IDLE",
                )
            ).upper()
        )

    def _on_progress(
        self,
        payload: Any,
    ) -> None:

        if not self._matches(
            payload
        ):

            return

        self.progress_bar.setValue(
            int(
                payload.get(
                    "progress",
                    0,
                )
            )
        )

        step_name = payload.get(
            "step_name",
            "",
        )

        if step_name:

            self.lbl_current_test.setText(
                "Current Test: "
                f"{step_name}"
            )

    def _on_current_step(
        self,
        payload: Any,
    ) -> None:

        if not self._matches(
            payload
        ):

            return

        step_name = payload.get(
            "step",
            payload.get(
                "test_name",
                "",
            ),
        )

        self.lbl_current_test.setText(
            "Current Test: "
            f"{step_name or '-'}"
        )

    def _on_execution_finished(
        self,
        payload: Any,
    ) -> None:

        if not self._matches(
            payload
        ):

            return

        status = payload.get(
            "overall_result",
            payload.get(
                "status",
                "IDLE",
            ),
        )

        self.status_chip.set_status(
            str(
                status
            ).upper()
        )