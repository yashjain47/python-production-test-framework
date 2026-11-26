import sys
from pathlib import Path

from PyQt5.QtGui import QPixmap
from PyQt5 import QtWidgets, uic
from PyQt5.QtCore import Qt, QDateTime, QTimer
from PyQt5.QtWidgets import QWidget, QApplication, QMainWindow, QMessageBox, QVBoxLayout, QPushButton, QGridLayout, QSizePolicy, QHBoxLayout

sys.path.append(str(Path(__file__).resolve().parent.parent))

from communication.signals import signals

from app.dut_panel import DUTManager
from app.log_viewer import Log_viewer
from app.messagebox import MessageBox
from app.status_panel import StatusPanel
from app.control_panel import ControlPanel
from app.realtime_panel import RealtimePanel
from app.operator_panel import OperatorManager
from app.dashboard.widgets.system_menu import SystemMenu
from app.dashboard.widgets.station_menu import StationMenu
from app.widgets.dut_tab_controller import DutTabController
from app.pages.settings.settings_window import SettingsWindow
from app.dashboard.dialogs.admin_login_dialog import LoginDialog

from backend.test_manager import TestManager
from backend.reset.reset_manager import ResetManager
from backend.execution.test_context import test_context
from backend.config.config_manager import config_manager
from backend.station.station_manager import StationManager
from backend.startup.startup_manager import StartupManager
from backend.logging.logger import get_logger, init_logger, log


init_logger()

logger = get_logger(__name__)
config_manager.load()
config_manager.validate()

logger.info("Configuration Loaded")
logger.info("Application Started")

ALL_PATH = {}
root_dir = None
ui_path = None
logo_path = None




def init_paths():
    """
    Initialize application paths.
    """

    global ALL_PATH
    global root_dir
    global ui_path
    global logo_path

    root_dir = (Path(__file__).resolve().parent.parent)
    ui_path = (root_dir / "ui" / "mainwindow.ui")
    logo_path = str(root_dir / "images" / "logo.png")

    ALL_PATH["ui_path"] = ui_path
    ALL_PATH["root_dir"] = root_dir
    ALL_PATH["logo_path"] = logo_path


class MainWindow(QMainWindow):
    """
    Main production dashboard.

    DUT configuration:

        dut_count = 1
            Existing single-DUT UI

        dut_count > 1
            Dynamic multi-DUT dashboard
    """

    def __init__(self,):
        super().__init__()

        uic.loadUi(str(ui_path), self)
        self.settings_window = None
        
        
        # Ensure centralwidget layout has zero outer margins if desired
        if self.centralwidget.layout() is not None:
            self.centralwidget.layout().setContentsMargins(6, 6, 6, 6)
            self.centralwidget.layout().setSpacing(4)


        # Backend
        self.station_manager = StationManager()
        self.test_manager = TestManager(self.station_manager)

        # Existing application objects
        self.dut = DUTManager(self, self.station_manager,)
        self.startup = StartupManager()
        self.logview = Log_viewer(self)
        self.realtime = RealtimePanel(self)
        self.operator = OperatorManager(self, self.station_manager,)
        self.reset_manager = ResetManager(self)
        self.control = ControlPanel(self, ALL_PATH, self.station_manager, self.test_manager, )
        self.status_panel = StatusPanel(self, ALL_PATH,)

        # Configuration
        self.station = config_manager.station()
        self.helpers = config_manager.helpers()

        # Legacy single-DUT context synchronization
        self._sync_station_context()

        # Dynamic UI mode
        self._setup_dynamic_dashboard()
        self._make_dashboard_responsive()

        # Station menu
        self.station_menu = StationMenu(self.station)
        self.btn_station.setMenu(self.station_menu)

        # System menu
        self.system_menu = SystemMenu()
        self.btn_system.setMenu(self.system_menu)

        # Logs
        station_id = self.station["station_id"]
        station_name = self.station["station_name"]
        
        log("INFO", f"STATION ID : {station_id}")
        log("INFO", f"STATION NAME : {station_name}")

        # Signals
        signals.todays_data.emit()
        signals.system_ready.connect(self.system_ready)
        signals.system_not_ready.connect(self.system_not_ready)
        signals.startup_progress.connect(self.update_startup_status)
        signals.target_time.emit(str(config_manager.target_cycle_time()))

        # UI
        self.init_ui()
        self.init_signals()

        # Startup
        QTimer.singleShot(100, self.startup.start,)

        # Clock
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)
        self.update_clock()




    # ---------------------------------------------------------
    # Dynamic DUT tabs
    # ---------------------------------------------------------
    def _setup_dynamic_dashboard(self):
    
        layout = self.findChild(QVBoxLayout, "verticalLayout",)

        if layout is None:
            raise RuntimeError("Main window verticalLayout was not found.")

        self.dut_tabs = DutTabController(window=self, station_manager=self.station_manager,)

        # ---------------------------------------------
        # Reduce vertical gap around DUT tabs.
        # ---------------------------------------------
        self.dut_tabs.setFixedHeight(36)
        layout.setSpacing(3)

        # Tabs remain directly below the station header.
        layout.insertWidget(2, self.dut_tabs)
        self.active_dut_slot = 1

        # ---------------------------------------------
        # START ALL button (multi-DUT only).
        # ---------------------------------------------
        self.btn_start_all = QPushButton("▶ START ALL DUTs", self, )
        self.btn_start_all.setObjectName("btn_start_all")
        self.btn_start_all.setMinimumHeight(35)

        self.btn_start_all.setStyleSheet("""
            QPushButton {
                background-color: #1565C0;
                color: white;
                border-radius: 5px;
                min-height: 35px;
                font: bold 10pt "Segoe UI";
            }

            QPushButton:hover {
                background-color: #0D4F99;
            }

            QPushButton:pressed {
                background-color: #093A73;
            }

            QPushButton:disabled {
                background-color: #9E9E9E;
                color: white;
            }
        """)

        self.btn_start_all.setVisible(self.station_manager.dut_count > 1)

        control_layout = self.findChild(QGridLayout, "gridLayout_2",)

        if control_layout is None:
            raise RuntimeError("TEST CONTROL gridLayout_2 was not found.")

        # Add as a third row, spanning both columns.
        control_layout.addWidget(self.btn_start_all, 2, 0, 1, 2,)

        # Connect the new button.
        self.btn_start_all.clicked.connect(self.control.start_all)
        
        
        # ---------------------------------------------
        # RESET ALL button (multi-DUT only)
        # ---------------------------------------------
        self.btn_reset_all = QPushButton("↻ RESET ALL DUTs", self)
        self.btn_reset_all.setObjectName("btn_reset_all")
        self.btn_reset_all.setMinimumHeight(35)

        self.btn_reset_all.setStyleSheet("""
            QPushButton {
                background-color: #C62828;
                color: white;
                border-radius: 5px;
                min-height: 35px;
                font: bold 10pt "Segoe UI";
            }

            QPushButton:hover {
                background-color: #A51D1D;
            }

            QPushButton:pressed {
                background-color: #7F1515;
            }

            QPushButton:disabled {
                background-color: #9E9E9E;
                color: white;
            }
        """)

        self.btn_reset_all.setVisible(self.station_manager.dut_count > 1)

        # Add below START ALL.
        control_layout.addWidget(self.btn_reset_all, 3, 0, 1, 2,)

        # Reuse existing reset/retest workflow.
        self.btn_reset_all.clicked.connect(self.control.reset_all)


    # ---------------------------------------------
    # Dashboard Responsive
    # ---------------------------------------------
    def _make_dashboard_responsive(self):
        """
        Remove fixed width/height caps so all panels and inputs
        stretch smoothly across the full window width.
        """
        # 1. Remove width caps on panels and text inputs
        expanding_widgets = [
            "dut_info",
            "testcases",
            "live_logger",
            "groupBox_7",        # Operator
            "groupBox_9",        # Today's Data
            "groupBox_8",        # DUT Information
            "groupBox_19",       # Test Control
            "groupBox_16",       # Live Execution
            "groupBox_17",       # Test Case List
            "groupBox_18",       # Real Time Values
            "txt_serial_number", # Remove 300px max width
            "txt_model",
            "txt_batch",
        ]

        for name in expanding_widgets:
            widget = self.findChild(QWidget, name)
            if widget is not None:
                widget.setMinimumSize(0, 0)
                widget.setMaximumSize(16777215, 16777215)
                widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        # Keep QLineEdits fixed vertically so they don't become tall boxes
        for edit_name in ["txt_serial_number", "txt_model", "txt_batch"]:
            edit = self.findChild(QWidget, edit_name)
            if edit is not None:
                edit.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        # 2. Top row horizontal stretch (Operator | Data | DUT Info | Controls)
        top_layout = self.findChild(QHBoxLayout, "horizontalLayout_3")
        if top_layout is not None:
            top_layout.setStretch(0, 2)
            top_layout.setStretch(1, 1)
            top_layout.setStretch(2, 3)
            top_layout.setStretch(3, 2)

        # 3. Execution row horizontal stretch (Live Exec | Test List | Real-Time)
        execution_layout = self.findChild(QHBoxLayout, "horizontalLayout_29")
        if execution_layout is not None:
            execution_layout.setStretch(0, 2)
            execution_layout.setStretch(1, 2)
            execution_layout.setStretch(2, 5)

        # 4. Main vertical layout stretch (accounting for dut_tabs at index 2)
        # 0: header | 1: line | 2: dut_tabs | 3: dut_info | 4: line_4 | 5: testcases | 6: footer | 7: live_logger
        main_layout = self.findChild(QVBoxLayout, "verticalLayout")
        if main_layout is not None:
            main_layout.setStretch(0, 0)  # header
            main_layout.setStretch(1, 0)  # line
            main_layout.setStretch(2, 0)  # dut_tabs
            main_layout.setStretch(3, 2)  # dut_info
            main_layout.setStretch(4, 0)  # line_4
            main_layout.setStretch(5, 4)  # testcases
            main_layout.setStretch(6, 0)  # footer
            main_layout.setStretch(7, 3)  # live_logger

        # 5. Keep footer compact vertically while stretching horizontally
        footer = self.findChild(QWidget, "footer")
        if footer is not None:
            footer.setMaximumSize(16777215, 45)
            footer.setMinimumSize(0, 40)
            footer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)


    # ---------------------------------------------------------
    # Context
    # ---------------------------------------------------------
    def _sync_station_context(self):

        station = config_manager.station()
        test_context.station.station_id = station["station_id"]
        test_context.station.station_name = station["station_name"]


    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------
    def init_ui(self):

        self.setWindowTitle("DASHBOARD [SW Ver-1.1]")
        self.resize(1366, 828)
        self.setMinimumSize(1024, 650)

        pixmap = QPixmap(logo_path)
        self.lbl_logo.setPixmap(pixmap)
        self.progressbar.setValue(0)


    # ---------------------------------------------------------
    # Signals
    # ---------------------------------------------------------
    def init_signals(self):

        self.btn_scan.clicked.connect(self.operator.scan)
        self.btn_start.clicked.connect(self.control.start)
        self.btn_stop.clicked.connect(self.control.stop)
        self.btn_retest.clicked.connect(self.control.retest)
        self.btn_expand.clicked.connect(self.logview.show_full_logs)
        self.btn_setting.clicked.connect(self.open_settings)
        signals.message_info.connect(self.show_info)
        signals.message_warning.connect(self.show_warning)
        signals.message_error.connect(self.show_error)

        # Enter = Start
        self.txt_serial_number.returnPressed.connect(self.btn_start.click)


    # ---------------------------------------------------------
    # Center
    # ---------------------------------------------------------
    def center_window(self):

        qr = self.frameGeometry()
        cp = QtWidgets.QDesktopWidget().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())


    # ---------------------------------------------------------
    # Settings
    # ---------------------------------------------------------
    def open_settings(self):

        if self.settings_window is None:

            login = LoginDialog()

            if not login.exec_():
                return

            self.settings_window = SettingsWindow()
            self.settings_window.destroyed.connect(self._settings_destroyed)

        self.settings_window.show()
        self.settings_window.raise_()
        self.settings_window.activateWindow()


    def _settings_destroyed(self):
        self.settings_window = None


    # ---------------------------------------------------------
    # Startup status
    # ---------------------------------------------------------
    def system_ready(self):

        ready_text = self.helpers["READY"]
        self.btn_system.setText(f"🖥 SYSTEM : {ready_text}")
        self.btn_start.setEnabled(True)


    def system_not_ready(self):

        not_ready_text = self.helpers["NOT_READY"]
        self.btn_system.setText(f"🖥 SYSTEM : {not_ready_text}")
        self.btn_start.setEnabled(False)


    def update_startup_status(self, text):

        configuring_text = self.helpers["CONFIGURING"]
        self.btn_system.setText(f"🖥 SYSTEM : {configuring_text}")
        logger.info(f"{configuring_text} {text}...")


    # ---------------------------------------------------------
    # Clock
    # ---------------------------------------------------------
    def update_clock(self):

        now = QDateTime.currentDateTime()

        self.lbl_clock.setText("🕒 " + now.toString("hh:mm:ss"))
        self.lbl_date.setText("📅 " + now.toString("dd-MMM-yyyy"))


    # ---------------------------------------------------------
    # Messages
    # ---------------------------------------------------------
    def show_info(self, title, message):
        MessageBox.info(self, title, message)


    def show_warning(self, title, message):
        MessageBox.warning(self, title, message)


    def show_error(self, title, message):
        MessageBox.error(self, title, message)


    # ---------------------------------------------------------
    # Close
    # ---------------------------------------------------------
    def closeEvent(self, event):

        reply = MessageBox.question(self, "Exit", ("Are you sure you want to exit?"))

        if reply != QMessageBox.Yes:
            event.ignore()
            return

        try:
            self.test_manager.shutdown()

        except Exception:
            pass

        if self.settings_window:
            self.settings_window.close()

        event.accept()




# -------------------------------------------------------------
# Main
# -------------------------------------------------------------
if __name__ == "__main__":

    init_paths()

    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True,)

    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    win.center_window()
    sys.exit(app.exec())