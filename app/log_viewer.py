
from datetime import datetime

from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTextEdit
from PyQt5.QtGui import QTextCharFormat, QColor, QTextCursor, QFont

from communication.signals import signals


class Log_viewer:
    """Station-wide and per-DUT live log viewer."""

    COLORS = {
        "INFO": "#FFFFFF",
        "PASS": "#00E676",
        "FAIL": "#FF1744",
        "ERROR": "#FF1744",
        "WARNING": "#FFD600",
        "DEBUG": "#64B5F6",
        "MES": "#CE93D8",
        "INSTRUMENT": "#4DD0E1",
        "SKIP": "#B0BEC5",
        "TIMEOUT": "#FF9100",
        "ABORT": "#FF9100",
    }

    def __init__(self, window):
        self.window = window
        self.active_slot = 1

        self.station_entries = []
        self.slot_entries = {}

        self.popup_viewer = None
        self.dialog = None

        signals.log.connect(self.log_append)
        signals.slot_log.connect(self.slot_log_append)

    def set_active_slot(self, slot_id):
        self.active_slot = int(slot_id)

        if self.dialog is not None:
            self.dialog.setWindowTitle(
                f"Live Logs - DUT {self.active_slot}"
            )

        self._render()

    def _append_entry(
        self,
        message,
        level="INFO",
        slot_id=None,
    ):
        entry = {
            "message": str(message),
            "level": str(level).upper(),
            "datetime": datetime.now(),
        }

        if slot_id is None:
            self.station_entries.append(entry)
            self.station_entries = self.station_entries[-2000:]
        else:
            slot_id = int(slot_id)
            entries = self.slot_entries.setdefault(slot_id, [])
            entries.append(entry)
            self.slot_entries[slot_id] = entries[-2000:]

        if slot_id is None or int(slot_id) == self.active_slot:
            self._render()

    def log_append(self, message, level="INFO"):
        """Receive station-wide application logs."""
        self._append_entry(message, level)

    def slot_log_append(self, payload):
        """Receive per-DUT testcase logs."""
        if not isinstance(payload, dict):
            return

        slot_id = payload.get(
            "slot_id",
            payload.get("slot"),
        )

        if slot_id is None:
            return

        self._append_entry(
            message=payload.get("message", ""),
            level=payload.get("level", "INFO"),
            slot_id=slot_id,
        )

    def _visible_entries(self):
        entries = list(self.station_entries)
        entries.extend(
            self.slot_entries.get(self.active_slot, [])
        )

        entries.sort(
            key=lambda item: item["datetime"]
        )

        return entries

    def _render(self):
        widget = self.window.log_tab
        widget.clear()

        cursor = widget.textCursor()
        cursor.movePosition(QTextCursor.End)

        for entry in self._visible_entries():
            level = entry["level"]

            fmt = QTextCharFormat()
            fmt.setForeground(
                QColor(self.COLORS.get(level, "#FFFFFF"))
            )

            font = QFont("Consolas", 10)

            if level in (
                "PASS",
                "FAIL",
                "ERROR",
                "TIMEOUT",
                "ABORT",
            ):
                font.setBold(True)

            fmt.setFont(font)

            timestamp = entry["datetime"].strftime(
                "%H:%M:%S"
            )

            cursor.insertText(
                f"[{timestamp}] [{level}] "
                f"{entry['message']}\n",
                fmt,
            )

        widget.setTextCursor(cursor)
        widget.ensureCursorVisible()

        # Keep the expanded popup synchronized with the main viewer.
        self._render_popup()

    def show_full_logs(self):
        if (
            self.dialog is not None
            and self.dialog.isVisible()
        ):
            self.dialog.raise_()
            self.dialog.activateWindow()
            return

        self.dialog = QDialog(self.window)
        self.dialog.setWindowTitle(
            f"Live Logs - DUT {self.active_slot}"
        )

        layout = QVBoxLayout(self.dialog)

        self.popup_viewer = QTextEdit()
        self.popup_viewer.setReadOnly(True)

        self.popup_viewer.setStyleSheet("""
            QTextEdit {
                background-color: #1E1E1E;
                color: #DCDCDC;
                border: 1px solid #404040;
                border-radius: 6px;
                padding: 5px;
                font-family: Consolas;
                font-size: 10pt;
            }
        """)

        layout.addWidget(self.popup_viewer)

        self.dialog.resize(1200, 800)

        self.dialog.show()
        self._render_popup()

    def _render_popup(self):
        if (
            self.popup_viewer is None
            or self.dialog is None
            or not self.dialog.isVisible()
        ):
            return

        self.popup_viewer.setPlainText(
            self.window.log_tab.toPlainText()
        )

        cursor = self.popup_viewer.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.popup_viewer.setTextCursor(cursor)
        self.popup_viewer.ensureCursorVisible()
