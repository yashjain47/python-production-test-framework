from PyQt5 import uic
from pathlib import Path
from PyQt5.QtWidgets import QMainWindow
from app.status_message import StatusMessage

from app.pages.general_page import GeneralController
from app.pages.station_page import StationController
from app.pages.testplan.test_plan_page import TestPlanController
from app.pages.test_execution_page import TestExecutionController
from app.pages.limits_page import LimitsController
from app.pages.firmware_page import FirmwareController
from app.pages.instruments_page import InstrumentController
from app.pages.server_page import ServerController
from app.pages.report_page import ReportController
from app.pages.about_page import AboutController






class SettingsWindow(QMainWindow):

    def __init__(self):

        super().__init__()
        self.controllers = {}

        ui = (
            Path(__file__).parent.parent.parent.parent
            / "ui"
            / "settings"
            / "settings.ui"
        )

        uic.loadUi(str(ui), self)
        self.status = StatusMessage(self.statusbar)
        self.load_pages()


        self.btn_save.clicked.connect(self.save_current_page)
        self.btn_cancel.clicked.connect(self.cancel_current_page)
        self.btn_restore.clicked.connect(self.restore_current_page)
        self.stack_pages.currentChanged.connect(self.page_changed)

        self.list_pages.currentRowChanged.connect(self.stack_pages.setCurrentIndex)
        self.list_pages.setCurrentRow(0)
        self.stack_pages.setCurrentIndex(0)



    def load_pages(self):

        controllers = {
            "general.ui": GeneralController,
            "station.ui": StationController,
            "test_plan.ui": TestPlanController,
            "test_execution.ui": TestExecutionController,
            "limits.ui": LimitsController,
            "firmware.ui": FirmwareController,
            "instruments.ui": InstrumentController,
            "server.ui": ServerController,
            "reports.ui": ReportController,
            "about.ui": AboutController,
        }

        pages = {
            "General"           : "general.ui",
            "Station"           : "station.ui",
            "Test Plan"         : "test_plan.ui",
            "Test Execution"    : "test_execution.ui",
            "Limits"            : "limits.ui",
            "Firmware"          : "firmware.ui",
            "Instruments"       : "instruments.ui",
            "Server"            : "server.ui",
            "Report"            : "reports.ui",
            "About"             : "about.ui",
        }

        for page in pages.values():

            path = (
                Path(__file__).parent.parent.parent.parent
                / "ui"
                / "settings"
                / page
            )

            widget = uic.loadUi(str(path))
            self.stack_pages.addWidget(widget)


            controller_class = controllers[page]
            controller = controller_class(widget, self)

            self.controllers[widget] = controller
            



    def current_controller(self):

        widget = self.stack_pages.currentWidget()
        return self.controllers.get(widget)
    

    def save_current_page(self):

        controller = self.current_controller()
        if controller and hasattr(controller, "save"):
            controller.save()


    def cancel_current_page(self):

        controller = self.current_controller()
        if controller and hasattr(controller, "load"):
            controller.load()


    def restore_current_page(self):

        controller = self.current_controller()
        if controller and hasattr(controller, "restore_defaults"):
            controller.restore_defaults()


    def page_changed(self):

        controller = self.current_controller()

        # Default
        self.btn_save.setVisible(True)
        self.btn_cancel.setVisible(True)
        self.btn_restore.setVisible(True)

        # About Page
        if isinstance(controller, AboutController):

            self.btn_save.hide()
            self.btn_cancel.hide()
            self.btn_restore.hide()

        # Test Plan Page
        elif isinstance(controller, TestPlanController):

            self.btn_cancel.hide()
            self.btn_restore.hide()