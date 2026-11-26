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
        # Clear legacy context
        # -------------------------
        test_context.results.clear()

        test_context.dut.serial = ""
        test_context.dut.model = ""
        test_context.dut.batch = ""

        test_context.start_time = None
        test_context.end_time = None
        test_context.execution_time = ""

        # -------------------------
        # Clear all DUT display caches
        # -------------------------
        if hasattr(self.window, "realtime"):
            self.window.realtime.slot_values.clear()

        if hasattr(self.window, "status_panel"):
            self.window.status_panel.slot_states.clear()

        if hasattr(self.window, "control"):
            test_case_panel = getattr(
                self.window.control,
                "test_case_list",
                None,
            )

            if test_case_panel is not None:
                if hasattr(test_case_panel, "slot_items"):
                    test_case_panel.slot_items.clear()

                if hasattr(test_case_panel, "slot_steps"):
                    test_case_panel.slot_steps.clear()

        # -------------------------
        # Clear current DUT UI
        # -------------------------
        self.window.txt_serial_number.clear()
        self.window.txt_model.clear()
        self.window.txt_batch.clear()

        self.window.testcase_list.clear()
        self.window.realtime_value.clear()

        # -------------------------
        # Current step / progress
        # -------------------------
        self.window.lbl_current_step.setText("-")
        self.window.lbl_progress.setText("-")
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
        # Final result / runtime
        # -------------------------
        self.window.lbl_final_status.clear()
        self.window.lbl_final_server_status.clear()
        self.window.lbl_runtime.clear()

        target = config_manager.station().get(
            "target_cycle_time",
            "-",
        )

        self.window.lbl_cycletime.setText(
            f"{target} sec"
        )

        # -------------------------
        # Enable DUT identity fields
        # -------------------------
        self.window.txt_model.setEnabled(True)
        self.window.txt_batch.setEnabled(True)
        self.window.txt_serial_number.setEnabled(True)

        # -------------------------
        # Enable controls
        # -------------------------
        if hasattr(self.window, "btn_start"):
            self.window.btn_start.setEnabled(True)

        if hasattr(self.window, "btn_start_all"):
            self.window.btn_start_all.setEnabled(True)

        if hasattr(self.window, "btn_reset_all"):
            self.window.btn_reset_all.setEnabled(True)

        state_machine.change_state(
            AppState.IDLE
        )

        log(
            "INFO",
            "All DUTs reset. System ready for next batch."
        )
