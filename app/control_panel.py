from typing import Any
from PyQt5.QtWidgets import QMessageBox

from communication.signals import signals
from app.dut_panel import DUTManager
from app.messagebox import MessageBox
from app.test_list import TestCaseList
from backend.logging.logger import log
from backend.test_manager import TestManager
from backend.config.config_manager import config_manager
from backend.station.station_manager import StationManager
from backend.execution.state_machine import AppState, state_machine


class ControlPanel:
    """
    Existing single-DUT control panel compatibility layer.

    In multi-DUT mode the same commands operate on the
    configured DUT set through TestManager / StationManager.
    """

    def __init__(self, window, ALL_PATH: dict[str, Any], station_manager: StationManager, test_manager: TestManager, ):

        self.window = window

        self.ALL_PATH = ALL_PATH
        self.station_manager = station_manager
        self.test_manager = test_manager
        self.test_case_list = TestCaseList(self.window, self.ALL_PATH,)
        self.dutmanager = DUTManager(self.window, self.station_manager,)


    # ---------------------------------------------------------
    # System readiness
    # ---------------------------------------------------------
    def _is_system_ready(self, allow_not_ready: bool = False):

        try:
            self.window.realtime_value.clear()
            self.window.testcase_list.clear()

        except AttributeError:
            pass

        helpers = config_manager.helpers()
        system_status = self.window.btn_system.text()

        if (not allow_not_ready and helpers["NOT_READY"] in system_status):
            self._handle_error("System is not Ready!!!")
            return False

        if (helpers["CONFIGURING"] in system_status):
            self._handle_error("System is currently configuring.")
            return False

        return True



    # ---------------------------------------------------------
    # Start
    # --------------------------------------------------------- 
    def start(self):
        
        try:
            if not self._is_system_ready():
                return

            dut_count = self.station_manager.dut_count

            # ---------------------------------------------
            # SINGLE DUT MODE
            # ---------------------------------------------
            if dut_count == 1:
                if not self.dutmanager.dut_check(slot_id=1):
                    return

                signals.start_test.emit()
                self.window.btn_start.setEnabled(False)
                return

            # ---------------------------------------------
            # MULTI DUT MODE
            # Start only the currently selected DUT tab.
            # ---------------------------------------------
            slot_id = int(getattr(self.window, "active_dut_slot", 1))

            # Validate operator before assigning DUT.
            if not self.dutmanager._operator_ready():
                self._handle_error("Please fill the operator details correctly.")
                return

            # Save the selected tab's identity into its own slot.
            dut_tabs = getattr(self.window, "dut_tabs", None,)

            if dut_tabs is None:
                self._handle_error("DUT tab controller is not initialized.")
                return

            if not dut_tabs.save_slot(slot_id):
                self._handle_error(f"Please enter a valid serial number for DUT {slot_id}.")
                return

            # Verify that the selected slot has a serial.
            dut = self.station_manager.slot(slot_id)

            if not dut.serial:
                self._handle_error(f"Serial number is missing for DUT {slot_id}.")
                return

            # Start ONLY this DUT.
            signals.start_slots.emit([slot_id])
            self.window.btn_start.setEnabled(False)

        except Exception as error:
            self._handle_error(
                f"Error : {error}")



    # ---------------------------------------------------------
    # Stop / Pause / Resume
    # ---------------------------------------------------------
    def stop(self):

        if (self.test_manager.worker is None):
            return

        try:

            if state_machine.current_state == AppState.RUNNING:

                reply = (MessageBox.question(self.window, "Pause Test", ("Do you want to pause the current test?"),))

                if (reply != QMessageBox.Yes):
                    return

                signals.stop_test.emit()
                self.window.btn_stop.setText("Resume")
                return

            if state_machine.current_state == AppState.PAUSED:

                signals.stop_test.emit()
                self.window.btn_stop.setText( "Stop")

        except Exception as error:
            self._handle_error(f"Error : {error}")


    # ---------------------------------------------------------
    # Retest
    # ---------------------------------------------------------
   
    def retest(self):
        """Reset only the currently selected DUT."""

        try:
            slot_id = int(
                getattr(
                    self.window,
                    "active_dut_slot",
                    1,
                )
            )

            dut = self.station_manager.slot(slot_id)

            # Do not reset a DUT during execution.
            if dut.busy:
                MessageBox.warning(
                    self.window,
                    "Retest DUT",
                    (
                        f"DUT {slot_id} is currently running.\n\n"
                        "Stop this DUT before resetting it."
                    ),
                )
                return

            reply = MessageBox.question(
                self.window,
                "Retest DUT",
                (
                    f"Reset DUT {slot_id} only?\n\n"
                    "This will clear its serial number, model, "
                    "batch, and test results.\n\n"
                    "Other DUTs will not be affected."
                ),
            )

            if reply != QMessageBox.Yes:
                return

            # Reset only this slot.
            self.station_manager.clear_dut(slot_id)

            # Clear selected DUT display caches.
            if hasattr(self.window, "realtime"):
                self.window.realtime.slot_values.pop(
                    slot_id,
                    None,
                )
                self.window.realtime.set_active_slot(
                    slot_id
                )

            if hasattr(self.window, "status_panel"):
                self.window.status_panel.slot_states.pop(
                    slot_id,
                    None,
                )
                self.window.status_panel.set_active_slot(
                    slot_id
                )

            if hasattr(self.test_case_list, "slot_items"):
                self.test_case_list.slot_items.pop(
                    slot_id,
                    None,
                )

            if hasattr(self.test_case_list, "slot_steps"):
                self.test_case_list.slot_steps.pop(
                    slot_id,
                    None,
                )

            self.test_case_list.set_active_slot(
                slot_id
            )

            # Clear selected DUT display.
            self.window.txt_serial_number.clear()
            self.window.txt_model.clear()
            self.window.txt_batch.clear()

            self.window.lbl_current_step.setText("-")
            self.window.lbl_progress.setText("-")
            self.window.progressbar.setValue(0)
            self.window.lbl_status.setText("READY")

            if hasattr(self.window, "progress_label"):
                self.window.progress_label.setText("0 %")

            self.window.lbl_final_status.clear()
            self.window.lbl_final_server_status.clear()
            self.window.lbl_runtime.clear()

            self.window.realtime_value.clear()
            self.window.testcase_list.clear()

            self.window.txt_serial_number.setEnabled(True)
            self.window.txt_model.setEnabled(True)
            self.window.txt_batch.setEnabled(True)

            self.window.btn_start.setEnabled(True)

            if hasattr(self.window, "btn_start_all"):
                self.window.btn_start_all.setEnabled(True)

            log(
                "INFO",
                f"DUT {slot_id} reset successfully.",
            )

        except Exception as error:
            self._handle_error(
                f"Unable to reset DUT: {error}"
            )




    # ---------------------------------------------------------
    # Retest All
    # ---------------------------------------------------------
    
    def reset_all(self):
        """Reset every configured DUT slot."""

        try:
            dut_count = self.station_manager.dut_count

            # Check every DUT before resetting anything.
            busy_slots = []

            for slot_id in range(1, dut_count + 1):
                dut = self.station_manager.slot(slot_id)

                if dut.busy:
                    busy_slots.append(slot_id)

            if busy_slots:
                slots_text = ", ".join(
                    f"DUT {slot}" for slot in busy_slots
                )

                MessageBox.warning(
                    self.window,
                    "Reset All DUTs",
                    (
                        "Cannot reset all DUTs while "
                        f"{slots_text} are running.\n\n"
                        "Stop the running tests first."
                    ),
                )
                return

            reply = MessageBox.question(
                self.window,
                "Reset All DUTs",
                (
                    f"Reset all {dut_count} DUT slots?\n\n"
                    "All DUT serial numbers, models, batches, "
                    "and test results will be cleared."
                ),
            )

            if reply != QMessageBox.Yes:
                return

            # Reset all slots explicitly.
            self.station_manager.reset_slots(
                clear_identity=True,
            )

            # Clear UI and legacy context.
            # TestManager.reset_test will no longer reset
            # station slots after the change in Step 4.
            signals.reset_test.emit()

            # Re-enable controls.
            self.window.btn_start.setEnabled(True)

            if hasattr(self.window, "btn_start_all"):
                self.window.btn_start_all.setEnabled(True)

            if hasattr(self.window, "btn_reset_all"):
                self.window.btn_reset_all.setEnabled(True)

            state_machine.change_state(
                AppState.DUT_READY
            )

            log(
                "INFO",
                f"All {dut_count} DUT slots reset successfully.",
            )

        except Exception as error:
            self._handle_error(
                f"Unable to reset all DUTs: {error}"
            )


    # ---------------------------------------------------------
    # Error
    # ---------------------------------------------------------
    def _handle_error(self, message: str,):
        log("ERROR", message)
        
         
     
    # ---------------------------------------------------------
    # Start All
    # ---------------------------------------------------------   
    def start_all(self):
        """
        Start all DUT slots that are READY and have a serial number.

        Blank slots and slots already running/completed are skipped.
        """

        try:
            if not self._is_system_ready():
                return

            if self.station_manager.dut_count <= 1:
                return

            # Save identity of the currently selected DUT only.
            # Other slots already have their identity stored.
            active_slot = int(getattr(self.window, "active_dut_slot", 1, ))

            dut_tabs = getattr(self.window, "dut_tabs", None,)

            if dut_tabs is not None:
                dut_tabs.save_slot(active_slot)

            # Find all DUTs that are READY and have serial numbers.
            ready_duts = (self.station_manager.dut_manager.ready())

            slot_ids = [dut.slot_id for dut in ready_duts if dut.serial]

            if not slot_ids:
                self._handle_error("No DUTs are ready to start.")
                return

            # Start all ready DUTs in one request.
            signals.start_slots.emit(slot_ids)
            self.window.btn_start.setEnabled(False)
            self.window.btn_start_all.setEnabled(False)

        except Exception as error:
            self._handle_error(f"Unable to start all DUTs: {error}")
            
            
            
            
