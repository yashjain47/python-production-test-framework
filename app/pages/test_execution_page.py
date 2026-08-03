from app.messagebox import MessageBox
from backend.config.config_manager import config_manager


class TestExecutionController:

    def __init__(self, page, window):

        self.page = page
        self.window = window
        self.status = window.status

        self.load()


    def load(self):

        data = config_manager.test_execution()

        # ---------------- Execution ----------------

        self.page.spn_cycle_time.setValue(
            data.get("target_cycle_time", 60)
        )

        self.page.spn_timeout.setValue(
            data.get("overall_timeout", 300)
        )

        self.page.spn_delay_before_start.setValue(
            data.get("delay_before_start", 0)
        )

        # ---------------- Retry ----------------

        self.page.spn_maximum_retry.setValue(
            data.get("maximum_test_retry", 0)
        )

        self.page.spn_tp_retry.setValue(
            data.get("testpoint_retry", 0)
        )

        self.page.spn_retry_delay.setValue(
            data.get("retry_delay_ms", 500)
        )

        # ---------------- Failure Behaviour ----------------

        self.page.chk_stop.setChecked(
            data.get("stop_on_first_failure", False)
        )

        self.page.chk_retest.setChecked(
            data.get("allow_retest", True)
        )

        self.page.chk_reset_ui.setChecked(
            data.get("reset_ui_after_retest", True)
        )

        self.page.chk_enable_stop.setChecked(
            data.get("enable_stop_button", True)
        )

        self.page.chk_enable_pause.setChecked(
            data.get("enable_pause", True)
        )


        # ---------------- Execution Options ----------------

        self.page.chk_run_disabled.setChecked(
            data.get("run_disabled_testcases", False)
        )


        self.page.chk_stop_on_instrument.setChecked(
            data.get("stop_on_instrument_error", True)
        )

        self.page.chk_ignore_optional.setChecked(
            data.get("ignore_optional_testcases", False)
        )

        self.status.show("Changes discarded.")


    def save(self):

        try:

            if self.page.spin_retry.value() > 3:

                MessageBox.warning(
                    self.window,
                    "Validation",
                    "Maximum Test Retry cannot exceed 3."
                )
                return

            if self.page.spn_tp_retry.value() > 10:

                MessageBox.warning(
                    self.window,
                    "Validation",
                    "Maximum TP Retry cannot exceed 10."
                )
                return

            data = {

            "cycle_time":
                self.page.spn_cycle_time.value(),

            "timeout":
                self.page.spn_timeout.value(),

            "delay_before_start":
                self.page.spn_delay_before_start.value(),

            "maximum_retry":
                self.page.spn_maximum_retry.value(),

            "tp_retry":
                self.page.spn_tp_retry.value(),

            "retry_delay":
                self.page.spn_retry_delay.value(),

            "stop_on_failure":
                self.page.chk_stop.isChecked(),

            "allow_retest":
                self.page.chk_retest.isChecked(),

            "reset_ui":
                self.page.chk_reset_ui.isChecked(),

            "enable_stop_button":
                self.page.chk_enable_stop.isChecked(),

            "enable_pause":
                self.page.chk_enable_pause.isChecked(),

            "run_disabled_testcases":
                self.page.chk_run_disabled.isChecked(),

            "stop_on_instrument_error":
                self.page.chk_stop_on_instrument.isChecked(),

            "ignore_optional_testcases":
                self.page.chk_ignore_optional.isChecked()
            }

            config_manager.save("test_execution", data)
            self.status.show("✔ Test Execution Settings Saved successfully.")

        except Exception as e:
            self.status.show("X Test Execution Settings not updated.")


    def restore_defaults(self):

        # ---------------- Execution ----------------

        self.page.spn_cycle_time.setValue(60)
        self.page.spn_timeout.setValue(300)
        self.page.spn_delay_before_start.setValue(0)

        # ---------------- Retry ----------------

        self.page.spn_maximum_retry.setValue(3)
        self.page.spn_tp_retry.setValue(3)
        self.page.spn_retry_delay.setValue(1)

        # ---------------- Failure Behaviour ----------------

        self.page.chk_stop.setChecked(True)
        self.page.chk_retest.setChecked(True)
        self.page.chk_reset_ui.setChecked(True)
        self.page.chk_enable_stop.setChecked(True)
        self.page.chk_enable_pause.setChecked(True)

        # ---------------- Execution Options ----------------

        self.page.chk_run_disabled.setChecked(False)
        self.page.chk_stop_on_instrument.setChecked(True)
        self.page.chk_ignore_optional.setChecked(False)

        self.status.show("✔ Default Values Restored.")


