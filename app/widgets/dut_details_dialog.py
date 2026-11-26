from __future__ import annotations

from typing import Any

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QPushButton,
    QProgressBar,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
)

from communication.signals import signals


class DutDetailsDialog(QDialog):

    def __init__(
        self,
        station_manager: Any,
        slot_id: int,
        parent=None,
    ):

        super().__init__(
            parent
        )

        self.station_manager = (
            station_manager
        )

        self.slot_id = int(
            slot_id
        )

        self._build_ui()

        self._connect_signals()

        self.refresh()

    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------

    def _build_ui(
        self,
    ) -> None:

        self.setWindowTitle(
            f"DUT {self.slot_id} Details"
        )

        self.resize(
            950,
            720,
        )

        self.main_layout = (
            QVBoxLayout(
                self
            )
        )

        # -----------------------------------------------------
        # Header
        # -----------------------------------------------------

        header_box = QGroupBox(
            f"DUT {self.slot_id}"
        )

        header_layout = (
            QGridLayout(
                header_box
            )
        )

        self.lbl_serial = QLabel(
            "Serial: -"
        )

        self.lbl_status = QLabel(
            "Status: IDLE"
        )

        self.lbl_current_test = (
            QLabel(
                "Current Test: -"
            )
        )

        self.lbl_runtime = QLabel(
            "Runtime: -"
        )

        self.progress_bar = (
            QProgressBar()
        )

        self.progress_bar.setRange(
            0,
            100,
        )

        header_layout.addWidget(
            self.lbl_serial,
            0,
            0,
        )

        header_layout.addWidget(
            self.lbl_status,
            0,
            1,
        )

        header_layout.addWidget(
            self.lbl_current_test,
            1,
            0,
        )

        header_layout.addWidget(
            self.lbl_runtime,
            1,
            1,
        )

        header_layout.addWidget(
            self.progress_bar,
            2,
            0,
            1,
            2,
        )

        self.main_layout.addWidget(
            header_box
        )

        # -----------------------------------------------------
        # Realtime values
        # -----------------------------------------------------

        values_box = QGroupBox(
            "Real-Time Values"
        )

        values_layout = (
            QVBoxLayout(
                values_box
            )
        )

        self.values_table = (
            QTableWidget(
                0,
                4,
            )
        )

        self.values_table.setHorizontalHeaderLabels(
            [
                "Parameter",
                "Actual",
                "Reference",
                "Status",
            ]
        )

        self.values_table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )

        self.values_table.setSelectionBehavior(
            QTableWidget.SelectRows
        )

        values_layout.addWidget(
            self.values_table
        )

        self.main_layout.addWidget(
            values_box
        )

        # -----------------------------------------------------
        # Logs
        # -----------------------------------------------------

        logs_box = QGroupBox(
            "Live Logs"
        )

        logs_layout = (
            QVBoxLayout(
                logs_box
            )
        )

        self.log_viewer = (
            QPlainTextEdit()
        )

        self.log_viewer.setReadOnly(
            True
        )

        logs_layout.addWidget(
            self.log_viewer
        )

        self.main_layout.addWidget(
            logs_box
        )

        # -----------------------------------------------------
        # Controls
        # -----------------------------------------------------

        button_layout = (
            QHBoxLayout()
        )

        self.btn_pause = (
            QPushButton(
                "PAUSE"
            )
        )

        self.btn_resume = (
            QPushButton(
                "RESUME"
            )
        )

        self.btn_stop = (
            QPushButton(
                "STOP"
            )
        )

        self.btn_close = (
            QPushButton(
                "CLOSE"
            )
        )

        button_layout.addWidget(
            self.btn_pause
        )

        button_layout.addWidget(
            self.btn_resume
        )

        button_layout.addWidget(
            self.btn_stop
        )

        button_layout.addStretch()

        button_layout.addWidget(
            self.btn_close
        )

        self.main_layout.addLayout(
            button_layout
        )

    # ---------------------------------------------------------
    # Signals
    # ---------------------------------------------------------

    def _connect_signals(
        self,
    ) -> None:

        self.btn_pause.clicked.connect(
            self._pause
        )

        self.btn_resume.clicked.connect(
            self._resume
        )

        self.btn_stop.clicked.connect(
            self._stop
        )

        self.btn_close.clicked.connect(
            self.close
        )

        signals.dut_updated.connect(
            self._on_dut_updated
        )

        signals.dut_reset.connect(
            self._on_dut_reset
        )

        signals.progress.connect(
            self._on_progress
        )

        signals.status.connect(
            self._on_status
        )

        signals.current_step.connect(
            self._on_current_step
        )

        signals.runtime.connect(
            self._on_runtime
        )

        signals.test_result.connect(
            self._on_test_result
        )

        signals.slot_log.connect(
            self._on_slot_log
        )

        signals.execution_finished.connect(
            self._on_execution_finished
        )

    # ---------------------------------------------------------
    # Refresh
    # ---------------------------------------------------------

    def refresh(
        self,
    ) -> None:

        dut = (
            self.station_manager
            .slot(
                self.slot_id
            )
        )

        self.lbl_serial.setText(
            f"Serial: "
            f"{dut.serial or '-'}"
        )

        self.lbl_status.setText(
            f"Status: "
            f"{dut.status}"
        )

        self.lbl_current_test.setText(
            "Current Test: "
            f"{dut.current_step or '-'}"
        )

        self.progress_bar.setValue(
            int(
                dut.progress
                or 0
            )
        )

        self._refresh_values(
            dut.live_values
        )

    # ---------------------------------------------------------
    # Values
    # ---------------------------------------------------------

    def _refresh_values(
        self,
        values: dict[str, Any],
    ) -> None:

        self.values_table.setRowCount(
            0
        )

        for name, data in (
            values or {}
        ).items():

            row = (
                self.values_table
                .rowCount()
            )

            self.values_table.insertRow(
                row
            )

            if isinstance(
                data,
                dict,
            ):

                actual = data.get(
                    "actual",
                    data.get(
                        "value",
                        "",
                    ),
                )

                reference = data.get(
                    "reference",
                    data.get(
                        "expected",
                        "",
                    ),
                )

                status = data.get(
                    "status",
                    "INFO",
                )

            else:

                actual = data

                reference = ""

                status = "INFO"

            self._set_table_row(
                row=row,
                name=name,
                actual=actual,
                reference=reference,
                status=status,
            )

    def _set_table_row(
        self,
        *,
        row: int,
        name: Any,
        actual: Any,
        reference: Any,
        status: Any,
    ) -> None:

        self.values_table.setItem(
            row,
            0,
            QTableWidgetItem(
                str(name)
            ),
        )

        self.values_table.setItem(
            row,
            1,
            QTableWidgetItem(
                str(actual)
            ),
        )

        self.values_table.setItem(
            row,
            2,
            QTableWidgetItem(
                str(reference)
            ),
        )

        self.values_table.setItem(
            row,
            3,
            QTableWidgetItem(
                str(status)
            ),
        )

    # ---------------------------------------------------------
    # Controls
    # ---------------------------------------------------------

    def _pause(
        self,
    ) -> None:

        self.station_manager.pause_slot(
            self.slot_id
        )

    def _resume(
        self,
    ) -> None:

        self.station_manager.resume_slot(
            self.slot_id
        )

    def _stop(
        self,
    ) -> None:

        self.station_manager.stop_slot(
            self.slot_id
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

        payload_slot = payload.get(
            "slot_id",
            payload.get(
                "slot"
            ),
        )

        try:

            return (
                int(payload_slot)
                == self.slot_id
            )

        except (
            TypeError,
            ValueError,
        ):

            return False

    # ---------------------------------------------------------
    # DUT update
    # ---------------------------------------------------------

    def _on_dut_updated(
        self,
        payload: Any,
    ) -> None:

        if self._matches(
            payload
        ):

            self.refresh()

    # ---------------------------------------------------------
    # DUT reset
    # ---------------------------------------------------------

    def _on_dut_reset(
        self,
        payload: Any,
    ) -> None:

        if not self._matches(
            payload
        ):
            return

        self.values_table.setRowCount(
            0
        )

        self.log_viewer.clear()

        self.refresh()

    # ---------------------------------------------------------
    # Progress
    # ---------------------------------------------------------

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
                f"Current Test: "
                f"{step_name}"
            )

    # ---------------------------------------------------------
    # Status
    # ---------------------------------------------------------

    def _on_status(
        self,
        payload: Any,
    ) -> None:

        if not self._matches(
            payload
        ):
            return

        self.lbl_status.setText(
            f"Status: "
            f"{payload.get('status', 'IDLE')}"
        )

    # ---------------------------------------------------------
    # Current step
    # ---------------------------------------------------------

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
            f"Current Test: "
            f"{step_name or '-'}"
        )

    # ---------------------------------------------------------
    # Runtime
    # ---------------------------------------------------------

    def _on_runtime(
        self,
        payload: Any,
    ) -> None:

        if not self._matches(
            payload
        ):
            return

        self.lbl_runtime.setText(
            f"Runtime: "
            f"{payload.get('runtime', '-')}"
        )

    # ---------------------------------------------------------
    # Test result
    # ---------------------------------------------------------

    def _on_test_result(
        self,
        payload: Any,
    ) -> None:

        if not isinstance(
            payload,
            dict,
        ):
            return

        if not self._matches(
            payload
        ):
            return

        test_name = payload.get(
            "test_name",
            "",
        )

        actual = payload.get(
            "actual_value",
            "",
        )

        reference = payload.get(
            "reference_value",
            "",
        )

        status = payload.get(
            "test_result",
            payload.get(
                "status",
                "INFO",
            ),
        )

        if test_name:

            self._set_or_update_value(
                name=test_name,
                actual=actual,
                reference=reference,
                status=status,
            )

        extras = payload.get(
            "extras",
            {},
        )

        if isinstance(
            extras,
            dict,
        ):

            for name, value in (
                extras.items()
            ):

                self._set_or_update_value(
                    name=name,
                    actual=value,
                    reference="",
                    status="INFO",
                )

    def _set_or_update_value(
        self,
        *,
        name: str,
        actual: Any,
        reference: Any,
        status: Any,
    ) -> None:

        for row in range(
            self.values_table.rowCount()
        ):

            item = (
                self.values_table.item(
                    row,
                    0,
                )
            )

            if (
                item is not None
                and item.text()
                == str(name)
            ):

                self.values_table.item(
                    row,
                    1,
                ).setText(
                    str(actual)
                )

                self.values_table.item(
                    row,
                    2,
                ).setText(
                    str(reference)
                )

                self.values_table.item(
                    row,
                    3,
                ).setText(
                    str(status)
                )

                return

        row = (
            self.values_table
            .rowCount()
        )

        self.values_table.insertRow(
            row
        )

        self._set_table_row(
            row=row,
            name=name,
            actual=actual,
            reference=reference,
            status=status,
        )

    # ---------------------------------------------------------
    # Slot log
    # ---------------------------------------------------------

    def _on_slot_log(
        self,
        payload: Any,
    ) -> None:

        if not isinstance(
            payload,
            dict,
        ):
            return

        if not self._matches(
            payload
        ):
            return

        level = str(
            payload.get(
                "level",
                "INFO",
            )
        ).upper()

        message = str(
            payload.get(
                "message",
                "",
            )
        )

        test_name = payload.get(
            "test_name",
            "",
        )

        prefix = (
            f"[{test_name}] "
            if test_name
            else ""
        )

        self.log_viewer.appendPlainText(
            f"[{level}] "
            f"{prefix}"
            f"{message}"
        )

    # ---------------------------------------------------------
    # Execution finished
    # ---------------------------------------------------------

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
                "",
            ),
        )

        if status:

            self.lbl_status.setText(
                f"Status: "
                f"{status}"
            )

        execution_time = payload.get(
            "execution_time",
            "",
        )

        if execution_time:

            self.lbl_runtime.setText(
                f"Runtime: "
                f"{execution_time}"
            )

        self.refresh()