from __future__ import annotations

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QLabel


class SlotStatusChip(QLabel):
    """
    Reusable status indicator for DUT cards.
    """

    STATUS_STYLES = {

        "IDLE": (
            "#616161",
            "#EEEEEE",
        ),

        "READY": (
            "#1565C0",
            "#E3F2FD",
        ),

        "RUNNING": (
            "#EF6C00",
            "#FFF3E0",
        ),

        "PAUSED": (
            "#6A1B9A",
            "#F3E5F5",
        ),

        "PASS": (
            "#2E7D32",
            "#E8F5E9",
        ),

        "FAIL": (
            "#C62828",
            "#FFEBEE",
        ),

        "ERROR": (
            "#B71C1C",
            "#FFCDD2",
        ),

        "ABORT": (
            "#37474F",
            "#ECEFF1",
        ),

        "STOPPING": (
            "#E65100",
            "#FFF3E0",
        ),
    }

    def __init__(
        self,
        status: str = "IDLE",
        parent=None,
    ):

        super().__init__(
            parent
        )

        self.setAlignment(
            Qt.AlignCenter
        )

        self.setMinimumWidth(
            80
        )

        self.set_status(
            status
        )

    def set_status(
        self,
        status: str,
    ) -> None:

        normalized = str(
            status or "IDLE"
        ).strip().upper()

        text_color, background = (
            self.STATUS_STYLES.get(
                normalized,
                self.STATUS_STYLES[
                    "IDLE"
                ],
            )
        )

        self.setText(
            normalized
        )

        self.setStyleSheet(
            f"""
            QLabel {{
                color: {text_color};
                background-color: {background};
                border: 1px solid {text_color};
                border-radius: 10px;
                padding: 4px 10px;
                font-weight: bold;
            }}
            """
        )
        