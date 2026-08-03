from backend.config.config_manager import config_manager


class ReportController:

    def __init__(self, page, window):

        self.page = page
        self.window = window
        self.status = window.status

        self.load()


    def load(self):

        data = config_manager.reports() 
        self.page.spn_days.setValue(data.get("archive_days", 30))
        self.page.txt_folder.setText(data.get("output_folder", ""))
        self.page.chk_csv_save.setChecked(data.get("csv", True))
        self.page.chk_excel_save.setChecked(data.get("excel", True))

        self.status.show("Changes discarded.")


    def save(self):

        try:

            data = {

                "csv": self.page.chk_csv_save.isChecked(),
                "excel": self.page.chk_excel_save.isChecked(),
                "output_folder": self.page.txt_folder.text(),
                "archive_days": self.page.spn_days.value(),
            }

            # SAVING ALL DETAILS IN JSON FILE
            config_manager.save("reports", data)

            self.status.show("✔ Report Settings Saved successfully.")


        except Exception as e:
            self.status.show("X Report Settings not updated.")


    def restore_defaults(self):

        self.page.txt_folder.setText("Reports")        
        self.page.spn_days.setValue(30)
        self.page.chk_csv_save.setChecked(True)
        self.page.chk_excel_save.setChecked(False)

        self.status.show("✔ Default Values restored.")


