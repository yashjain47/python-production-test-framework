from __future__ import annotations

from typing import Any

from PyQt5.QtCore import (
    pyqtSignal,
)

from PyQt5.QtWidgets import (
    QGridLayout,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.widgets.dut_card import (
    DutCard,
)


class DutGrid(QWidget):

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
        station_manager: Any,
        parent=None,
    ):

        super().__init__(
            parent
        )

        self.station_manager = (
            station_manager
        )

        self.cards = {}

        self._build_ui()

        self.rebuild()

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
            0,
            0,
            0,
            0,
        )

        self.scroll_area = (
            QScrollArea()
        )

        self.scroll_area.setWidgetResizable(
            True
        )

        self.scroll_area.setFrameShape(
            QScrollArea.NoFrame
        )

        self.container = (
            QWidget()
        )

        self.grid_layout = (
            QGridLayout(
                self.container
            )
        )

        self.grid_layout.setContentsMargins(
            8,
            8,
            8,
            8,
        )

        self.grid_layout.setSpacing(
            12
        )

        self.scroll_area.setWidget(
            self.container
        )

        self.main_layout.addWidget(
            self.scroll_area
        )

    # ---------------------------------------------------------
    # Rebuild
    # ---------------------------------------------------------

    def rebuild(
        self,
    ) -> None:

        self._clear()

        slots = (
            self.station_manager
            .slots
        )

        columns = (
            self._column_count(
                len(slots)
            )
        )

        for index, dut in enumerate(
            slots
        ):

            card = (
                DutCard(
                    slot_id=dut.slot_id
                )
            )

            card.update_from_dut(
                dut
            )

            card.open_details.connect(
                self.open_details.emit
            )

            card.assign_requested.connect(
                self.assign_requested.emit
            )

            card.stop_requested.connect(
                self.stop_requested.emit
            )

            card.reset_requested.connect(
                self.reset_requested.emit
            )

            row = (
                index
                // columns
            )

            column = (
                index
                % columns
            )

            self.grid_layout.addWidget(
                card,
                row,
                column,
            )

            self.cards[
                dut.slot_id
            ] = card

        for column in range(
            columns
        ):

            self.grid_layout.setColumnStretch(
                column,
                1,
            )

    def refresh(
        self,
    ) -> None:

        self.rebuild()

    def card(
        self,
        slot_id: int,
    ):

        return self.cards.get(
            int(slot_id)
        )

    # ---------------------------------------------------------
    # Layout
    # ---------------------------------------------------------

    @staticmethod
    def _column_count(
        dut_count: int,
    ) -> int:

        if dut_count <= 1:

            return 1

        if dut_count == 2:

            return 2

        if dut_count <= 4:

            return 2

        if dut_count <= 8:

            return 4

        return 5

    # ---------------------------------------------------------
    # Clear
    # ---------------------------------------------------------

    def _clear(
        self,
    ) -> None:

        self.cards.clear()

        while (
            self.grid_layout.count()
        ):

            item = (
                self.grid_layout.takeAt(
                    0
                )
            )

            widget = (
                item.widget()
            )

            if widget is not None:

                widget.deleteLater()