from communication.signals import signals

from backend.logging.logger import *
from backend.config.config_manager import config_manager
from backend.execution.test_context import test_context
from backend.execution.state_machine import state_machine, AppState


class ResetManager:

    def __init__(self, window):

        self.window = window
        signals.reset_test.connect(self.reset)

    def reset(self):

        # -------------------------
        # Clear Context
        # -------------------------
        test_context.results.clear()

        test_context.dut.serial = ""
        test_context.dut.model = ""
        test_context.dut.batch = ""

        test_context.start_time = None
        test_context.end_time = None
        test_context.execution_time = ""


        # -------------------------
        # Clear DUT UI
        # -------------------------
        self.window.txt_serial_number.clear()
        self.window.txt_model.clear()
        self.window.txt_batch.clear()


        # -------------------------
        # Clear Testcase List
        # -------------------------
        self.window.testcase_list.clear()


        # -------------------------
        # Clear Realtime Values
        # -------------------------
        self.window.realtime_value.clear()


        # -------------------------
        # Current Step
        # -------------------------
        self.window.lbl_current_step.setText("-")
        self.window.lbl_progress.setText("-")


        # -------------------------
        # Progress
        # -------------------------
        self.window.progressbar.setValue(0)

        if hasattr(self.window, "progress_label"):
            self.window.progress_label.setText("0 %")

        # -------------------------
        # Status
        # -------------------------
        self.window.lbl_status.setText("READY")


        # -------------------------
        # Logs
        # -------------------------
        self.window.log_tab.clear()


        # -------------------------
        # Final Status
        # -------------------------
        self.window.lbl_final_status.clear()
        self.window.lbl_final_server_status.clear()
        self.window.lbl_runtime.clear()
        target = config_manager.station().get("target_cycle_time", "-")

        self.window.lbl_cycletime.setText(f"{target} sec")


        # -------------------------
        # Enable
        # -------------------------
        self.window.txt_model.setEnabled(True)
        self.window.txt_batch.setEnabled(True)  
        self.window.txt_serial_number.setEnabled(True)
        
        state_machine.change_state(AppState.IDLE)
        log("INFO",  "System Ready For Next DUT")
