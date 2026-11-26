from communication.signals import signals
from PyQt5.QtWidgets import QTabWidget, QWidget, QMessageBox


class DutTabController(QTabWidget):
    """Dynamic DUT tabs with independent slot display state."""

    STATUS_COLORS = {
        "IDLE": "#808080",
        "WAITING": "#808080",
        "READY": "#1565C0",
        "DUT_READY": "#1565C0",
        "OPERATOR_READY": "#1565C0",
        "RUNNING": "#E68A00",
        "RETRYING": "#E68A00",
        "PAUSED": "#D99A00",
        "STOPPING": "#D99A00",
        "PASS": "#2E7D32",
        "SUCCESS": "#2E7D32",
        "FINISHED": "#2E7D32",
        "FAIL": "#C62828",
        "FAILED": "#C62828",
        "ERROR": "#C62828",
        "ABORT": "#C62828",
    }

    def __init__(self, window, station_manager):
        super().__init__(window)

        self.window = window
        self.station_manager = station_manager
        self.active_slot = 1

        self.setObjectName("dutTabWidget")
        self.setDocumentMode(True)
        self.setMovable(False)
        self.setUsesScrollButtons(True)

        self.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #D5DCE5;
                background: #F4F6F9;
                top: -1px;
            }

            QTabBar::tab {
                background: #E5EAF0;
                color: #263445;
                padding: 8px 24px;
                margin-right: 3px;
                border: 1px solid #D5DCE5;
                border-bottom: none;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
                min-width: 75px;
                font-weight: bold;
            }

            QTabBar::tab:selected {
                background: #FFFFFF;
                color: #1976D2;
                border-bottom: 2px solid #1976D2;
            }
        """)

        self._create_tabs()
        self.currentChanged.connect(self._on_tab_changed)

        signals.dut_updated.connect(self._on_dut_updated)
        signals.dut_reset.connect(self._on_dut_updated)
        signals.status.connect(self._on_status)
        signals.final_status.connect(self._on_final_status)

        self.load_selected_dut()

    @property
    def dut_count(self):
        return self.station_manager.dut_count

    def _create_tabs(self):
        for slot_id in range(1, self.dut_count + 1):
            self.addTab(QWidget(), f"DUT {slot_id}")
            self._update_tab_color(slot_id, "IDLE")

        self.setVisible(self.dut_count > 1)

    def selected_slot(self):
        return self.currentIndex() + 1

    def _on_tab_changed(self, index):
        if index < 0:
            return

        previous_slot = self.active_slot
        next_slot = index + 1

        if previous_slot != next_slot:
            self.save_slot(previous_slot)

        self.active_slot = next_slot
        self.window.active_dut_slot = next_slot

        self.load_selected_dut()

        # Refresh every DUT-specific panel.
        if hasattr(self.window, "status_panel"):
            self.window.status_panel.set_active_slot(next_slot)

        if hasattr(self.window, "realtime"):
            self.window.realtime.set_active_slot(next_slot)

        if hasattr(self.window, "logview"):
            self.window.logview.set_active_slot(next_slot)

        if hasattr(self.window, "control"):
            panel = getattr(self.window.control, "test_case_list", None)
            if panel:
                panel.set_active_slot(next_slot)

    def save_slot(self, slot_id):
        """
        Save identity information for one DUT slot.

        Important:
        - Unchanged identity is not saved again.
        - Running DUTs can be switched/viewed without assignment errors.
        - Blank DUT slots are allowed.
        - Identity changes are not allowed while a DUT is running.
        """

        try:
            slot_id = int(slot_id)

            if not 1 <= slot_id <= self.dut_count:
                return False

            # Get currently stored DUT identity.
            dut = self.station_manager.slot(slot_id)

            # Read identity from UI.
            serial = self.window.txt_serial_number.text().strip()
            model = self.window.txt_model.text().strip()
            batch = self.window.txt_batch.text().strip()

            # Currently stored identity.
            current_serial = (dut.serial or "").strip()
            current_model = (dut.model or "").strip()
            current_batch = (dut.batch or "").strip()

            # ---------------------------------------------
            # 1. If identity is unchanged, do nothing.
            # ---------------------------------------------
            if (
                serial == current_serial
                and model == current_model
                and batch == current_batch
            ):
                self._refresh_tab_tooltip(slot_id, dut)
                return True

            # ---------------------------------------------
            # 2. Allow an empty slot to remain empty.
            # ---------------------------------------------
            if not serial:
                if not current_serial:
                    return True

                return False

            # ---------------------------------------------
            # 3. Do not change identity while DUT is running.
            # ---------------------------------------------
            if dut.busy:
                QMessageBox.warning(
                    self.window,
                    "DUT Assignment",
                    (
                        f"DUT slot {slot_id} is currently running.\n"
                        "Its identity cannot be changed."
                    ),
                )
                return False

            # ---------------------------------------------
            # 4. Save changed identity.
            # ---------------------------------------------
            updated_dut = self.station_manager.set_dut_identity(
                slot_id=slot_id,
                serial=serial,
                model=model,
                batch=batch,
            )

            self._refresh_tab_tooltip(
                slot_id,
                updated_dut,
            )

            return True

        except Exception as error:

            QMessageBox.warning(
                self.window,
                "DUT Assignment",
                f"Could not save DUT {slot_id}:\n{error}",
            )

            return False
        
        
    def load_selected_dut(self):
        slot_id = self.selected_slot()

        if not 1 <= slot_id <= self.dut_count:
            return

        dut = self.station_manager.slot(slot_id)

        self.active_slot = slot_id
        self.window.active_dut_slot = slot_id

        widgets = (
            ("txt_serial_number", dut.serial),
            ("txt_model", dut.model),
            ("txt_batch", dut.batch),
        )

        for name, value in widgets:
            widget = getattr(self.window, name)
            widget.blockSignals(True)
            widget.setText(value or "")
            widget.blockSignals(False)

        enabled = not dut.busy
        self.window.txt_serial_number.setEnabled(enabled)
        self.window.txt_model.setEnabled(enabled)
        self.window.txt_batch.setEnabled(enabled)

        self._refresh_tab_tooltip(slot_id, dut)

        if hasattr(self.window, "status_panel"):
            self.window.status_panel.set_active_slot(slot_id)

        if hasattr(self.window, "realtime"):
            self.window.realtime.set_active_slot(slot_id)

        if hasattr(self.window, "logview"):
            self.window.logview.set_active_slot(slot_id)

        if hasattr(self.window, "control"):
            panel = getattr(self.window.control, "test_case_list", None)
            if panel:
                panel.set_active_slot(slot_id)

    
    def _update_tab_color(self, slot_id, status):
        from PyQt5.QtGui import QColor

        index = int(slot_id) - 1

        if not 0 <= index < self.count():
            return

        color_value = self.STATUS_COLORS.get(
            str(status).upper(),
            self.STATUS_COLORS["IDLE"],
        )

        self.tabBar().setTabTextColor(index, QColor(color_value))

        dut = self.station_manager.slot(slot_id)
        self._refresh_tab_tooltip(slot_id, dut)


    def _refresh_tab_tooltip(self, slot_id, dut):
        index = int(slot_id) - 1
        if not 0 <= index < self.count():
            return

        self.setTabToolTip(
            index,
            (
                f"Serial: {dut.serial or '-'}\n"
                f"Model: {dut.model or '-'}\n"
                f"Batch: {dut.batch or '-'}\n"
                f"Status: {dut.status or 'IDLE'}"
            ),
        )

    def _on_status(self, payload):
        if isinstance(payload, dict):
            slot_id = payload.get("slot_id", payload.get("slot"))
            status = payload.get("status")
        else:
            # Global state-machine transitions are not per-DUT.
            return

        if slot_id is None or status is None:
            return

        try:
            self._update_tab_color(int(slot_id), status)
        except (TypeError, ValueError, IndexError):
            return

    def _on_final_status(self, payload):
        if not isinstance(payload, dict):
            return

        slot_id = payload.get("slot_id", payload.get("slot"))
        status = payload.get("status", payload.get("overall_result"))

        if slot_id is None or status is None:
            return

        try:
            self._update_tab_color(int(slot_id), status)
        except (TypeError, ValueError, IndexError):
            return

    def _on_dut_updated(self, payload):
        if not isinstance(payload, dict):
            return

        slot_id = payload.get("slot_id", payload.get("slot"))
        if slot_id is None:
            return

        try:
            slot_id = int(slot_id)
            dut = self.station_manager.slot(slot_id)
        except (TypeError, ValueError, IndexError):
            return

        self._refresh_tab_tooltip(slot_id, dut)
        self._update_tab_color(slot_id, dut.status)

        if slot_id == self.selected_slot():
            self.load_selected_dut()
