import easygui
from threading import Lock
from PyQt5.QtWidgets import QMessageBox

lock = Lock()

class MessageBox:
    """Common Message Box Utility"""

    STYLE = """
    QMessageBox{
        background:#2b2b2b;
    }

    QLabel{
        color:white;
        font:11pt "Segoe UI";
        min-width:260px;
    }

    QPushButton{
        background:#1976D2;
        color:white;
        border:none;
        border-radius:4px;
        min-width:90px;
        min-height:28px;
        padding:4px;
    }

    QPushButton:hover{
        background:#2196F3;
    }

    QPushButton:pressed{
        background:#1565C0;
    }
    """

    @classmethod
    def _show(
        cls,
        parent,
        title,
        text,
        icon,
        buttons=QMessageBox.Ok,
        default_button=QMessageBox.Ok,
    ):

        msg = QMessageBox(parent)

        msg.setWindowTitle(title)
        msg.setText(text)
        msg.setIcon(icon)

        msg.setStandardButtons(buttons)
        msg.setDefaultButton(default_button)

        msg.setTextInteractionFlags(msg.textInteractionFlags() | 1) 
        msg.setStyleSheet(cls.STYLE)

        return msg.exec()

    # -------------------------------------------------

    @classmethod
    def info(cls, parent, title, text):

        return cls._show(
            parent,
            f"ℹ️ {title}",
            text,
            QMessageBox.Information
        )

    # -------------------------------------------------

    @classmethod
    def warning(cls, parent, title, text):

        return cls._show(
            parent,
            f"⚠️ {title}",
            text,
            QMessageBox.Warning
        )

    # -------------------------------------------------

    @classmethod
    def critical(cls, parent, title, text):

        return cls._show(
            parent,
            f"🚨 {title}",
            text,
            QMessageBox.Critical
        )
    


    @classmethod
    def error(cls, parent, title, text):

        return cls._show(
            parent,
            f"❌ {title}",
            text,
            QMessageBox.Error
        )

    # -------------------------------------------------

    @classmethod
    def question(cls, parent, title, text):
        
        return cls._show(
            parent,
            f"❓ {title}",
            text,
            QMessageBox.Question,
            buttons=QMessageBox.Yes | QMessageBox.No,
            default_button=QMessageBox.No
        )
    


    def msg_popup(msg, title="", image=None):
        try:
            lock_status = lock.acquire()
            easygui.msgbox(msg, title, image=image)
            lock_status = lock.release()
        except:
            if lock_status:
                lock_status = lock.release()
                

    def msg_popup_yes_no(msg, title=""):
        try:
            lock_status = lock.acquire()
            a = easygui.buttonbox(msg, title, choices=("YES","NO"),default_choice="YES")
            lock_status = lock.release()
        except:
            a = None
            if lock_status:
                lock_status = lock.release()
        return a
    

    def msg_popup_pass_fail(msg, title=""):
        try:
            lock_status = lock.acquire()
            a = easygui.buttonbox(msg, title, choices=("PASS","FAIL"), default_choice="PASS")
            lock_status = lock.release()
        except:
            a = None
            if lock_status:
                lock_status = lock.release()
        return a
