import os
import sys
import easygui
import logging
from threading import Lock


lock1 = Lock()

def msg_popup_yes_no(msg, title):
    try:
        lock_status = lock1.acquire()
        a = easygui.buttonbox(msg, title,choices=("YES","NO"),default_choice="YES")
        lock_status = lock1.release()
    except:
        a = None
        if lock_status:
            lock_status = lock1.release()
    return a

def msg_popup(msg, title):
    try:
        lock_status = lock1.acquire()
        easygui.msgbox(msg, title)
        lock_status = lock1.release()
    except:
        if lock_status:
            lock_status = lock1.release()

def msg_popup_intbox(msg, title):
    try:
        lock_status = lock1.acquire()
        res = easygui.integerbox(msg, title, upperbound=1000)
        lock_status = lock1.release()
    except:
        res = None
        if lock_status:
            lock_status = lock1.release()
    return res        

def msg_popup_enterbox(msg, title):
    try:
        lock_status = lock1.acquire()
        res = easygui.enterbox(msg, title)
        lock_status = lock1.release()
    except:
        res = None
        if lock_status:
            lock_status = lock1.release()
    return res        

class Logger:
    def __init__(self, filename, callback=None):

        os.makedirs(os.path.dirname(filename), exist_ok=True)

        self.console = sys.stdout
        self.file = open(filename, 'a', encoding='utf-8')
        self.callback = callback  

    def write(self, message):
        if not isinstance(message, str):
            message = str(message)

        self.console.write(message)
        self.file.write(message)
        self.file.flush()

        if self.callback:
            self.callback(message)

    def flush(self):
        self.console.flush()
        self.file.flush()



class StreamToLogger:
    def __init__(self, logger, level):
        self.logger = logger
        self.level = level

    def write(self, message):
        message = message.strip()
        if message:
            self.logger.log(self.level, message)

    def flush(self):
        pass


def setup_logger(log_file):

    os.makedirs(os.path.dirname(log_file), exist_ok=True)

    logger = logging.getLogger("MY_APP")  
    logger.setLevel(logging.DEBUG)

    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter("%(asctime)s - %(levelname)s : %(message)s",datefmt="%d/%m/%Y %I:%M:%S %p")

    # Console
    console_handler = logging.StreamHandler(sys.__stdout__)
    console_handler.setFormatter(formatter)

    # File
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger