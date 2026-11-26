from __future__ import annotations

from typing import Any

from PyQt5.QtCore import (
    pyqtSignal,
)

from PyQt5.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.messagebox import (
    MessageBox,
)

from app.widgets.dut_assign_dialog import (
    DutAssignDialog,
)

from app.widgets.dut_details_dialog import (
    DutDetailsDialog,
)

from app.widgets.dut_grid import (
    DutGrid,
)

from communication.signals import (
    signals,
)


class DutDashboardPage(QWidget):

    slot_opened = pyqtSignal(
        int
    )

    def __init__(
        self,
        station_manager: Any,
        parent=None,
    ):

        super().__init__(
            parent
        )

        self.station_manager = (
            station_manager
        )

        self.detail_dialogs = {}

        self._build_ui()

        self._connect_signals()

        self.refresh()

    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------

    def _build_ui(
        self,
    ) -> None:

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

        summary = (
            QHBoxLayout()
        )

        self.lbl_station = (
            QLabel()
        )

        self.lbl_mode = (
            QLabel()
        )

        self.lbl_slots = (
            QLabel()
        )

        self.lbl_statistics = (
            QLabel()
        )

        summary.addWidget(
            self.lbl_station
        )

        summary.addStretch()

        summary.addWidget(
            self.lbl_mode
        )

        summary.addWidget(
            self.lbl_slots
        )

        summary.addWidget(
            self.lbl_statistics
        )

        self.main_layout.addLayout(
            summary
        )

        controls = (
            QHBoxLayout()
        )

        self.btn_start = (
            QPushButton(
                "START READY DUTs"
            )
        )

        self.btn_stop = (
            QPushButton(
                "STOP ALL"
            )
        )

        self.btn_reset = (
            QPushButton(
                "RESET ALL"
            )
        )

        controls.addWidget(
            self.btn_start
        )

        controls.addWidget(
            self.btn_stop
        )

        controls.addWidget(
            self.btn_reset
        )

        controls.addStretch()

        self.main_layout.addLayout(
            controls
        )

        self.dut_grid = (
            DutGrid(
                station_manager=(
                    self.station_manager
                )
            )
        )

        self.main_layout.addWidget(
            self.dut_grid
        )

    # ---------------------------------------------------------
    # Signals
    # ---------------------------------------------------------

    def _connect_signals(
        self,
    ) -> None:

        self.btn_start.clicked.connect(
            self.start_ready
        )

        self.btn_stop.clicked.connect(
            lambda:
            signals.stop_slots.emit(
                None
            )
        )

        self.btn_reset.clicked.connect(
            lambda:
            signals.reset_test.emit()
        )

        self.dut_grid.open_details.connect(
            self.open_slot
        )

        self.dut_grid.assign_requested.connect(
            self.assign_slot
        )

        self.dut_grid.stop_requested.connect(
            self.stop_slot
        )

        self.dut_grid.reset_requested.connect(
            self.reset_slot
        )

        signals.dut_updated.connect(
            self.refresh
        )

        signals.dut_reset.connect(
            self.refresh
        )

        signals.todays_data.connect(
            self.refresh
        )

        signals.engine_finished.connect(
            self.refresh
        )

    # ---------------------------------------------------------
    # Start
    # ---------------------------------------------------------

    def start_ready(
        self,
    ) -> None:

        ready = (
            self.station_manager
            .dut_manager
            .ready()
        )

        slot_ids = [
            dut.slot_id
            for dut in ready
        ]

        if not slot_ids:

            MessageBox.warning(
                self,
                "Start Test",
                "No DUT is ready.",
            )

            return

        signals.start_slots.emit(
            slot_ids
        )

    # ---------------------------------------------------------
    # Assign
    # ---------------------------------------------------------

    def assign_slot(
        self,
        slot_id: int,
    ) -> None:

        dut = (
            self.station_manager
            .slot(
                slot_id
            )
        )

        dialog = (
            DutAssignDialog(
                slot_id=slot_id,
                parent=self,
                existing={
                    "serial":
                        dut.serial,

                    "model":
                        dut.model,

                    "batch":
                        dut.batch,

                    "mac":
                        dut.mac,
                },
            )
        )

        if (
            dialog.exec_()
            != dialog.Accepted
        ):

            return

        data = (
            dialog.get_data()
        )

        try:

            self.station_manager.set_dut_identity(
                slot_id=slot_id,
                serial=data["serial"],
                model=data["model"],
                batch=data["batch"],
                mac=data["mac"],
            )

            self.refresh()

        except Exception as error:

            MessageBox.error(
                self,
                "DUT Assignment",
                str(error),
            )

    # ---------------------------------------------------------
    # Stop
    # ---------------------------------------------------------

    def stop_slot(
        self,
        slot_id: int,
    ) -> None:

        signals.stop_slots.emit(
            [
                int(slot_id)
            ]
        )

    # ---------------------------------------------------------
    # Reset
    # ---------------------------------------------------------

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

            self.refresh()

        except Exception as error:

            MessageBox.error(
                self,
                "DUT Reset",
                str(error),
            )

    # ---------------------------------------------------------
    # Details
    # ---------------------------------------------------------

    def open_slot(
        self,
        slot_id: int,
    ) -> None:

        slot_id = int(
            slot_id
        )

        dialog = (
            self.detail_dialogs.get(
                slot_id
            )
        )

        if (
            dialog is None
            or not dialog.isVisible()
        ):

            dialog = (
                DutDetailsDialog(
                    station_manager=(
                        self.station_manager
                    ),
                    slot_id=slot_id,
                    parent=self,
                )
            )

            dialog.finished.connect(
                lambda _result,
                slot=slot_id:
                self._remove_dialog(
                    slot
                )
            )

            self.detail_dialogs[
                slot_id
            ] = dialog

        dialog.refresh()

        dialog.show()

        dialog.raise_()

        dialog.activateWindow()

        self.slot_opened.emit(
            slot_id
        )

    def _remove_dialog(
        self,
        slot_id: int,
    ) -> None:

        self.detail_dialogs.pop(
            int(slot_id),
            None,
        )

    # ---------------------------------------------------------
    # Refresh
    # ---------------------------------------------------------

    def refresh(
        self,
        *_args,
    ) -> None:

        station = (
            self.station_manager
            .station
        )

        self.lbl_station.setText(
            f"{station.station_id}"
            f" - "
            f"{station.station_name}"
        )

        self.lbl_mode.setText(
            f"Mode: "
            f"{station.execution_mode.value}"
        )

        self.lbl_slots.setText(
            f"DUT Slots: "
            f"{station.dut_count}"
        )

        self.lbl_statistics.setText(
            self._statistics_text()
        )

        self.dut_grid.refresh()

    def _statistics_text(
        self,
    ) -> str:

        station = (
            self.station_manager
            .station
        )

        return (
            f"PASS: "
            f"{station.passed} | "
            f"FAIL: "
            f"{station.failed} | "
            f"TOTAL: "
            f"{station.total} | "
            f"YIELD: "
            f"{station.yield_percent:.2f}%"
        )