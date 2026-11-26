from app.messagebox import MessageBox
from backend.config.config_manager import config_manager


class StationController:

    def __init__(self, page, window):

        self.page = page
        self.window = window
        self.status = window.status
        self.load()


    def load(self):

        data = config_manager.station()

        self.page.txt_station_id.setText(data.get("station_id", ""))
        self.page.txt_station_name.setText(data.get("station_name", ""))
        self.page.txt_line_name.setText(data.get("line_name", ""))
        self.page.spin_cycle_time.setValue(data.get("target_cycle_time", "-"))
        self.page.spin_dut_count.setValue(data.get("dut_count", 1))
        self.page.chk_operator_login.setChecked(data.get("operator_login_required", True))
        self.page.chk_offline_mode.setChecked(data.get("allow_offline_mode", False))
        self.status.show("Changes discarded.")


    def save(self):

        try:

            if not self.page.txt_station_id.text().strip():
                MessageBox.warning(self.window, "Validation", "Station ID cannot be empty.")
                return

            if not self.page.txt_station_name.text().strip():
                MessageBox.warning(self.window, "Validation", "Station Name cannot be empty.")
                return

            data = {
                "station_id": self.page.txt_station_id.text(),
                "station_name": self.page.txt_station_name.text(),
                "line_name": self.page.txt_line_name.text(),
                "target_cycle_time": self.page.spin_cycle_time.value(),
                "dut_count": self.page.spin_dut_count.value(),
                "operator_login_required": self.page.chk_operator_login.isChecked(),
                "allow_offline_mode": self.page.chk_offline_mode.isChecked(),
            }

            # SAVING ALL DETAILS IN JSON FILE
            config_manager.save("station", data)
            self.status.show("✔ Station Settings Saved successfully.")

        except Exception as e:
            self.status.show("X Station Settings not updated.")


    def restore_defaults(self):

        self.page.txt_station_id.setText("ST-01")
        self.page.txt_station_name.setText("Production Station")
        self.page.txt_line_name.setText("Line 1")
        self.page.spin_cycle_time.setValue(45)
        self.page.spin_dut_count.setValue(1)
        self.page.chk_operator_login.setChecked(True)
        self.page.chk_offline_mode.setChecked(False)

        data = {"pass": 0, "fail": 0, "total": 0, "yield": "0 %"}
        config_manager.update("station", data)

        self.status.show("✔ Default Values restored.")


