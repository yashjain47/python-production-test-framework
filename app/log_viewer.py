from datetime import datetime
from PyQt5.QtWidgets import QDialog, QVBoxLayout, QTextEdit
from PyQt5.QtGui import QTextCharFormat, QColor, QTextCursor, QFont

from backend.logging.logger import *
from communication.signals import signals



class Log_viewer:
    ''' Appending Logs in LOG VIEWER '''

    def __init__(self, window):
        self.window = window

        self.popup_viewer = None
        signals.log.connect(self.log_append)



    def show_full_logs(self):

        if hasattr(self, "dialog") and self.dialog.isVisible():
            self.dialog.raise_()
            self.dialog.activateWindow()
            return

        self.dialog = QDialog(self.window)
        self.dialog.setWindowTitle("Live Logs")

        layout = QVBoxLayout(self.dialog)

        self.popup_viewer = QTextEdit()
        self.popup_viewer.setStyleSheet(""" 
        
        QTextEdit{ background-color: #1E1E1E; color: #DCDCDC; border: 1px solid #404040; border-radius: 6px; padding: 5px; font-family: Consolas; font-size: 10pt; selection-background-color: #007ACC; selection-color: white; } 

        QScrollBar:vertical {border: none;background: #2D2D30;width: 12px;margin: 0px;}

        QScrollBar::handle:vertical {background: #5A5A5A;min-height: 25px;border-radius: 5px;}

        QScrollBar::handle:vertical:hover{background: #808080;}

        QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical{height: 0px;}

        QScrollBar:horizontal{height: 12px;background: #2D2D30;}

        QScrollBar::handle:horizontal{background: #5A5A5A;border-radius: 5px;}

        QScrollBar::handle:horizontal:hover{background: #808080;} """)
        

        self.popup_viewer.setReadOnly(True)

        # Share the same document
        self.popup_viewer.setDocument(self.window.log_tab.document())

        layout.addWidget(self.popup_viewer)
        self.dialog.resize(1200, 800)
        self.dialog.show()
                

    def log_append(self, message, level="INFO"):

        colors = {
            "INFO": "#FFFFFF",
            "PASS": "#00E676",
            "FAIL": "#FF1744",
            "ERROR": "#FF1744",
            "WARNING": "#FFD600",
            "DEBUG": "#64B5F6",
            "MES": "#CE93D8",
            "INSTRUMENT": "#4DD0E1"
        }

        current_time = datetime.now().strftime("%H:%M:%S")
        cursor = self.window.log_tab.textCursor()
        cursor.movePosition(QTextCursor.End)
        fmt = QTextCharFormat()

        fmt.setForeground(QColor(colors.get(level, "#FFFFFF")))

        font = QFont("Consolas", 10)
        if level in ["PASS", "FAIL", "ERROR"]:
            font.setBold(True)
        fmt.setFont(font)

        cursor.insertText(f"[{current_time}] [{level}] {message}\n", fmt)

        self.window.log_tab.setTextCursor(cursor)
        self.window.log_tab.ensureCursorVisible()



