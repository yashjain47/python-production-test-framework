from PyQt5.QtCore import QTimer


class StatusMessage:

    def __init__(self, statusbar):

        self.statusbar = statusbar
        self.timer = QTimer()

        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.clear)


    def show(self, message, type="PASS", timeout=3000 ):

        if str(type).upper() == "FAIL":
            color="#E50A0A"
        else:
            color="#2E7D32"

        self.statusbar.setStyleSheet(
            f"""
            QStatusBar {{
                color:{color};
                font:10pt "Segoe UI";
                font-weight:bold;
            }}
            """
        )

        self.statusbar.showMessage(message)
        self.timer.start(timeout)

    def clear(self):
        self.statusbar.clearMessage()