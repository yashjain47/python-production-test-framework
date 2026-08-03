from app.messagebox import MessageBox
from backend.config.config_manager import config_manager


class GeneralController:

    def __init__(self, page, window):

        self.page = page
        self.window = window
        self.status = window.status

        self.load()


    def load(self):

        data = config_manager.general() 

        self.page.txt_company.setText(
            data.get("company_name", "")
        )

        self.page.txt_application.setText(
            data.get("application_name", "")
        )

        self.page.lbl_version.setText(
            data.get("software_version", "")
        )

        self.page.chk_startup.setChecked(
            data.get("startup_checks", True)
        )


        self.status.show("Changes discarded.")


    def save(self):

        try:

            if not self.page.txt_company.text().strip():

                MessageBox.warning(
                    self.window,
                    "Validation",
                    "Company Name cannot be empty."
                )

                return

            if not self.page.txt_application.text().strip():

                MessageBox.warning(
                    self.window,
                    "Validation",
                    "Application Name cannot be empty."
                )

                return


            data = {

                "company_name": self.page.txt_company.text(),
                "application_name": self.page.txt_application.text(),
                "software_version": self.page.lbl_version.text(),
                "startup_checks": self.page.chk_startup.isChecked(),
            }

            # SAVING ALL DETAILS IN JSON FILE
            config_manager.save("general", data)

            self.status.show("✔ General Settings Saved successfully.")


        except Exception as e:
            self.status.show("X General Settings not updated.")


    def restore_defaults(self):

        self.page.txt_company.setText("VVDN Technologies")
        self.page.txt_application.setText("Production Test System")
        self.page.lbl_version.setText("1.0.1")
        self.page.chk_startup.setChecked(True)

        self.status.show("✔ Default Values restored.")





        