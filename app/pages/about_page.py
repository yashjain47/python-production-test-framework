import platform
from PyQt5.QtCore import QT_VERSION_STR
from backend.config.config_manager import config_manager


class AboutController:

    def __init__(self, page, window):

        self.page = page
        self.window = window

        self.load()


    def load(self):

        data = config_manager.about()

        self.page.lbl_sw_version.setText(data.get("software_version", ""))
        self.page.lbl_company.setText(data.get("company", ""))
        self.page.lbl_developer.setText(data.get("developer", ""))
        self.page.lbl_license.setText(data.get("license", ""))
        self.page.lbl_build_date.setText(data.get("build_date", ""))
        self.page.lbl_py_version.setText(platform.python_version())
        self.page.lbl_qt_version.setText(QT_VERSION_STR)

