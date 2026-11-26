from __future__ import annotations

from typing import Any

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from app.widgets.dut_details_dialog import (
    DutDetailsDialog,
)

from app.widgets.dut_grid import (
    DutGrid,
)


class StationDashboard(QWidget):
    """
    Multi-DUT station dashboard.

    For:
        dut_count = 1
        dut_count = 2
        dut_count = 4
        dut_count = 8
        dut_count = 10

    the UI is generated automatically.
    """

    slot_details_requested = pyqtSignal(int)

    def __init__(
        self,
        station_manager: Any,
        parent=None,
    ):
        super().__init__(parent)

        self.station_manager = (
            station_manager
        )

        self.detail_windows: dict[
            int,
            DutDetailsDialog,
        ] = {}

        self._build_ui()

    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------

    def _build_ui(self) -> None:

        self.main_layout = QVBoxLayout(
            self
        )

        self.main_layout.setContentsMargins(
            12,
            12,
            12,
            12,
        )

        # -----------------------------------------
        # Header
        # -----------------------------------------

        header_layout = QHBoxLayout()

        self.lbl_station = QLabel(
            self._station_title()
        )

        self.lbl_station.setStyleSheet(
            """
            QLabel {
                font-size: 20px;
                font-weight: bold;
            }
            """
        )

        self.lbl_mode = QLabel(
            self._mode_text()
        )

        self.lbl_dut_count = QLabel(
            self._dut_count_text()
        )

        header_layout.addWidget(
            self.lbl_station
        )

        header_layout.addStretch()

        header_layout.addWidget(
            self.lbl_mode
        )

        header_layout.addWidget(
            self.lbl_dut_count
        )

        self.main_layout.addLayout(
            header_layout
        )

        # -----------------------------------------
        # DUT Grid
        # -----------------------------------------

        self.dut_grid = DutGrid(
            station_manager=self.station_manager
        )

        self.dut_grid.open_details.connect(
            self.open_dut_details
        )

        self.dut_grid.stop_requested.connect(
            self.stop_dut
        )

        self.main_layout.addWidget(
            self.dut_grid
        )

    # ---------------------------------------------------------
    # Public API
    # ---------------------------------------------------------

    def refresh(self) -> None:

        self.lbl_station.setText(
            self._station_title()
        )

        self.lbl_mode.setText(
            self._mode_text()
        )

        self.lbl_dut_count.setText(
            self._dut_count_text()
        )

        self.dut_grid.refresh()

    def open_dut_details(
        self,
        slot_id: int,
    ) -> None:

        slot_id = int(
            slot_id
        )

        dialog = self.detail_windows.get(
            slot_id
        )

        if (
            dialog is None
            or not dialog.isVisible()
        ):

            dialog = DutDetailsDialog(
                station_manager=(
                    self.station_manager
                ),
                slot_id=slot_id,
                parent=self,
            )

            dialog.finished.connect(
                lambda _result,
                slot=slot_id:
                self._remove_detail_window(
                    slot
                )
            )

            self.detail_windows[
                slot_id
            ] = dialog

        dialog.refresh()

        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

        self.slot_details_requested.emit(
            slot_id
        )

    def stop_dut(
        self,
        slot_id: int,
    ) -> None:

        self.station_manager.stop_slot(
            int(slot_id)
        )

    # ---------------------------------------------------------
    # Helpers
    # ---------------------------------------------------------

    def _remove_detail_window(
        self,
        slot_id: int,
    ) -> None:

        self.detail_windows.pop(
            int(slot_id),
            None,
        )

    def _station_title(
        self,
    ) -> str:

        station = (
            self.station_manager.station
        )

        return (
            f"Station: "
            f"{station.station_id}"
            f" - "
            f"{station.station_name}"
        )

    def _mode_text(
        self,
    ) -> str:

        mode = (
            self.station_manager
            .execution_mode
            .value
        )

        return (
            f"Mode: {mode}"
        )

    def _dut_count_text(
        self,
    ) -> str:

        return (
            f"DUT Slots: "
            f"{self.station_manager.dut_count}"
        )