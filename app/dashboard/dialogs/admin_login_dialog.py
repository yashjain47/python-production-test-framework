from PyQt5 import uic
from pathlib import Path
from PyQt5.QtWidgets import QDialog

from app.messagebox import MessageBox
from backend.authentication.auth_manager import auth_manager


class LoginDialog(QDialog):

    def __init__(self):

        super().__init__()
        self.attempts = 0

        ui = (
            Path(__file__).parent.parent.parent.parent
            / "ui"
            / "dialogs"
            / "admin_login_dialog.ui"
        )


        uic.loadUi(str(ui), self)

        self.btn_login.clicked.connect(self.login)
        self.btn_cancel.clicked.connect(self.reject)

        # ENTER WORK AS LOGIN
        self.txt_password.returnPressed.connect(self.login)


    def login(self):

        username = self.cmb_username.currentText()
        password = self.txt_password.text()

        self.attempts += 1

        if auth_manager.login(username, password):
            self.accept()
            return

        if self.attempts >= 3:

            MessageBox.critical(
                self,
                "Login",
                "Too many invalid attempts."
            )

            self.reject()
            return

        MessageBox.warning(
            self,
            "Login",
            f"Invalid Username or Password.\nAttempts Left : {3-self.attempts}"
        )