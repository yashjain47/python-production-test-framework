import requests
from app.messagebox import MessageBox

from backend.logging.logger import *
from backend.config.config_manager import config_manager

class ServerController:

    def __init__(self, page, window):

        self.page = page
        self.window = window
        self.status = window.status

        self.load()

        self.page.btn_ping.clicked.connect(self.ping)
        self.page.btn_reconnect.clicked.connect(self.reconnect)
        self.page.btn_add.clicked.connect(self.add_details)


    def load(self):

        data = config_manager.server()

        self.page.txt_server_number.setText(
            data.get("server_number", "")
        )

        self.page.txt_timeout.setText(
            str(data.get("timeout", ""))
        )

        self.page.txt_retry.setText(
            str(data.get("retry_count", ""))
        )

        self.status.show("Changes discarded.")


    def save(self):

        try:
            server_type = self.page.cmb_server_type.currentText()

            if self.page.txt_server_number.text().strip() == "" and server_type == "GPTS":

                MessageBox.warning(
                    self.window,
                    "Validation",
                    "Server Number cannot be empty."
                )

                return

            data = {
                "server_number": self.page.txt_server_number.text(),
                "timeout": int(self.page.txt_timeout.text()),
                "retry_count": int(self.page.txt_retry.text()),
                "server_type": self.page.cmb_server_type.currentText()
            }

            config_manager.save("server", data)
            self.status.show("✔ Server settings saved.")

        except Exception as e:
            log("INFO",  e)
            self.status.show("X Server Settings not updated.")


    def restore_defaults(self):

        self.page.txt_server_number.setText("")
        self.page.txt_timeout.setText("30")
        self.page.txt_retry.setText("3")

        self.status.show("Default values restored.")


    def ping(self):

        data = config_manager.server()
        url = data.get("url","")

        if not url:

            MessageBox.warning(
                self.window,
                "Validation",
                "URL is empty."
            )
            return

        try:

            requests.get(url, timeout=int(self.page.txt_timeout.text()))

            MessageBox.info(
                self.window,
                "Ping",
                "Server Reachable"
            )

            self.status.show("Server Online.")


        except Exception:

            MessageBox.warning(
                self.window,
                "Ping",
                "Server Unreachable"
            )

            self.status.show("Server Offline.")


    def reconnect(self):

        self.status.show("Reconnecting...")
        self.ping()


    def add_details(self):
        
        if self.page.txt_username.text().strip() == "":

            MessageBox.warning(
                self.window,
                "Validation",
                "Username cannot be empty."
            )

            return

        if self.page.txt_password.text().strip() == "":

            MessageBox.warning(
                self.window,
                "Validation",
                "Password cannot be empty."
            )

            return

        if self.page.txt_stage_id.text().strip() == "":

            MessageBox.warning(
                self.window,
                "Validation",
                "Stage ID cannot be empty."
            )

            return

        if self.page.txt_stage_name.text().strip() == "":

            MessageBox.warning(
                self.window,
                "Validation",
                "Stage Name cannot be empty."
            )

            return
        

        data = {
            "username": self.page.txt_username.text(),
            "password": self.page.txt_password.text(),
            "stage_id": self.page.txt_stage_id.text(),
            "stage_name": self.page.txt_stage_name.text()
        }

        config_manager.save("server", data)
        self.status.show("✔ Server Details saved.")

        self.page.txt_username.clear(),
        self.page.txt_password.clear(),
        self.page.txt_stage_id.clear(),
        self.page.txt_stage_name.clear()



