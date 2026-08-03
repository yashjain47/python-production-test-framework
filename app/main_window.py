import sys
from pathlib import Path
from PyQt5.QtGui import *
from PyQt5 import QtWidgets, uic
from PyQt5.QtCore import Qt, QTimer, QDateTime
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox

sys.path.append(str(Path(__file__).resolve().parent.parent))

from app.dut_panel import DUTManager
from app.messagebox import MessageBox
from app.log_viewer import Log_viewer
from app.status_panel import StatusPanel
from app.control_panel import ControlPanel
from app.realtime_panel import RealtimePanel
from app.operator_panel import OperatorManager
from app.dashboard.widgets.system_menu import SystemMenu
from app.dashboard.widgets.station_menu import StationMenu
from app.pages.settings.settings_window import SettingsWindow
from app.dashboard.dialogs.admin_login_dialog import LoginDialog

from communication.signals import signals

from backend.logging.logger import *
from backend.test_manager import TestManager
from backend.logging.logger import get_logger
from backend.reset.reset_manager import ResetManager
from backend.execution.test_context import test_context
from backend.config.config_manager import config_manager
from backend.startup.startup_manager import StartupManager
from backend.logging.logger import init_logger

init_logger()

logger = get_logger(__name__)


config_manager.load()
config_manager.validate()
logger.info("Configuration Loaded")
logger.info("Application Started")



class MainWindow(QMainWindow):
    ''' MAIN WINDOW '''

    def __init__(self):
        super().__init__()
        uic.loadUi(ui_path, self)
        self.settings_window = None

        # Initializing Objects
        self.dut = DUTManager(self)
        self.startup = StartupManager()
        self.logview = Log_viewer(self)
        self.realtime = RealtimePanel(self)
        self.operator = OperatorManager(self)
        self.reset_manager = ResetManager(self)
        self.test_manager = TestManager()
        self.control = ControlPanel(self, ALL_PATH) 
        self.status_panel = StatusPanel(self, ALL_PATH)


        # SETTING STATION DETAILS IN UI 
        self.station = config_manager.station()
        self.helpers = config_manager.helpers()


        # STATION INFO IN UI
        self.station_menu = StationMenu(self.station)
        self.btn_station.setMenu(self.station_menu)


        # SYSTEM STATUS IN UI 
        self.system_menu = SystemMenu()
        self.btn_system.setMenu(self.system_menu)


        stationid = self.station['station_id']
        stationname = self.station['station_name']
        log("INFO", f"STATION ID : {stationid}")
        log("INFO", f"STATION NAME : {stationname}")


        # Todays Data
        signals.todays_data.emit()


        # FETCHING STATION DATA INTO TESTCONTEXT
        test_context.station.station_id = stationid
        test_context.station.station_name = stationname


        # SYSTEM HEALTH SIGNALS
        signals.startup_progress.connect(self.update_startup_status)
        signals.system_ready.connect(self.system_ready)
        signals.system_not_ready.connect(self.system_not_ready)


        # TARGET TIME SIGNAL
        signals.target_time.emit(str(config_manager.target_cycle_time()))


        # CONNECTING ALL BUTTONS
        self.init_ui()
        self.init_signals()


        # STARTUP MANAGER [PRE-REQUISITES] Starts after UI is visible
        QTimer.singleShot(100, self.startup.start)


        # UPDATING DATE & TIME IN UI
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)
        self.update_clock()


    def init_ui(self):
        ''' Setting Information of UI '''
        
        self.setWindowTitle("DASHBOARD [SW Ver-1.0]")
        self.resize(1366, 768)
        self.setMinimumSize(1366, 768)
        pixmap = QPixmap(logo_path)
        self.lbl_logo.setPixmap(pixmap)
        self.progressbar.setValue(0)


    def center_window(self):
        ''' Aligning Main Window at Center '''
        
        qr = self.frameGeometry()
        cp = QtWidgets.QDesktopWidget().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft()) 


    def init_signals(self):
        ''' Connecting Buttons with their Functions '''

        # BUTTON SIGNALS CONNECTED
        self.btn_scan.clicked.connect(self.operator.scan)
        self.btn_start.clicked.connect(self.control.start)
        self.btn_stop.clicked.connect(self.control.stop)
        self.btn_retest.clicked.connect(self.control.retest)
        self.btn_expand.clicked.connect(self.logview.show_full_logs)
        self.btn_setting.clicked.connect(self.open_settings)

        # MESSAGE BOX SIGNALS CONNECTED
        signals.message_info.connect(self.show_info)
        signals.message_warning.connect(self.show_warning)
        signals.message_error.connect(self.show_error)

        # ENTER AS CLICK
        self.txt_serial_number.returnPressed.connect(self.btn_start.click)


    def closeEvent(self, event):
        ''' Closing the GUI and all the Events '''

        reply = MessageBox.question(self, "Exit", "Are you sure you want to exit?")

        if reply != QMessageBox.Yes:
            event.ignore()
            return
        
        # Close Settings window if it is open
        if self.settings_window:
            self.settings_window.close()


        event.accept()


    def open_settings(self):

        if self.settings_window is None:
            login = LoginDialog()

            if login.exec_():
                self.settings_window = SettingsWindow()
                self.settings_window.show()

        self.settings_window.destroyed.connect(lambda: setattr(self, "settings_window", None))
        self.settings_window.show()
        self.settings_window.raise_()
        self.settings_window.activateWindow()


    def system_ready(self):

        READY = self.helpers['READY']
        self.btn_system.setText(f"🖥 SYSTEM : {READY}")


    def system_not_ready(self):

        NOT_READY = self.helpers['NOT_READY']
        self.btn_system.setText(f"🖥 SYSTEM : {NOT_READY}")
        self.btn_start.setEnabled(False)


    def update_startup_status(self, text):
        CONFIGURING = self.helpers['CONFIGURING']
        self.btn_system.setText(f"🖥 SYSTEM : {CONFIGURING}")
        logger.info(f"{CONFIGURING} {text}...")


    def update_clock(self):

        now = QDateTime.currentDateTime()

        self.lbl_clock.setText("🕒 " + now.toString("hh:mm:ss"))
        self.lbl_date.setText("📅 " + now.toString("dd-MMM-yyyy"))




    def show_info(self, title, message):
        MessageBox.info(self, title, message)

    def show_warning(self, title, message):
        MessageBox.warning(self, title, message)

    def show_error(self, title, message):
        MessageBox.error(self, title, message)





def init_paths():
    ''' Initializations of Variables & Paths '''

    # Global intent inside the function
    global ALL_PATH 
    global root_dir, ui_path
    global logo_path

    # Logs Collections (Fixed comment syntax)
    root_dir = Path(__file__).resolve().parent.parent

    # UI Path
    ui_path = root_dir / "ui" / "mainwindow.ui"

    # Asset Paths
    logo_path = str(root_dir / "images" / "logo.png")


    ALL_PATH['ui_path'] = ui_path
    ALL_PATH['root_dir'] = root_dir
    ALL_PATH['logo_path'] = logo_path





if __name__ == "__main__":
    ''' Calling the MAIN WINDOW '''


    # Initialize variables in global scope
    ALL_PATH = {}
    root_dir = base_dir = None
    ui_path = None
    log_folder = report_folder = logo_path = None


    # Mandatory.
    init_paths()
    

    # Execute Application
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    win.center_window()


    sys.exit(app.exec())

