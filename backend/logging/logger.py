
import logging
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler
from colorama import Fore, Style, init

from communication.signals import signals

init(autoreset=True)


LOG_DIR = Path(__file__).resolve().parents[2] / "Logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

RUNTIME_DIR = LOG_DIR / "runtime"
TEST_DIR = LOG_DIR / "test_logs"

RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
TEST_DIR.mkdir(parents=True, exist_ok=True)


LOGGER = None
LOG_FILE = None
TIME_STAMP = None



# ==========================================================
# Logger
# ==========================================================
def get_logger(name: str):

    logger = logging.getLogger(name)

    if logger.handlers:
        return logger
    
    logger.propagate = False

    logger.setLevel(logging.DEBUG)
    formatter = logging.Formatter("%(asctime)s | %(levelname)-8s | %(threadName)s | %(name)s | %(message)s")
    
    runtime_handler = RotatingFileHandler(
        RUNTIME_DIR / "runtime.log",
        maxBytes=5_000_000,
        backupCount=5,
        encoding="utf-8",
    )

    runtime_handler.setFormatter(formatter)
    runtime_handler.setLevel(logging.DEBUG)
    logger.addHandler(runtime_handler)

    return logger

def _console(level, color, message):
    current_time = datetime.now().strftime("%H:%M:%S")
    print(f"{color}[{current_time}] [{level:^8}] {message}{Style.RESET_ALL}")

def _write(level, message):

    global LOGGER

    if LOGGER is None:
        return

    if level == "ERROR":
        LOGGER.error(message)

    elif level == "WARNING":
        LOGGER.warning(message)

    elif level == "DEBUG":
        LOGGER.debug(message)

    else:
        LOGGER.info(message)

    for handler in LOGGER.handlers:
        handler.flush()



# ==========================================================
# Logger Initialization
# ==========================================================
def init_logger():

    """
    Called once when application starts.

    Creates:

    TEMP_2026-07-15_09-10-22.log
    """

    global LOGGER
    global LOG_FILE
    global TIME_STAMP


    TIME_STAMP = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    LOG_FILE = TEST_DIR / f"TEMP_{TIME_STAMP}.log"
    LOGGER = logging.getLogger("Production")
    LOGGER.handlers.clear()
    LOGGER.propagate = False
    LOGGER.setLevel(logging.DEBUG)

    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")

    handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5_000_000,
        backupCount=5,
        encoding="utf-8",
        delay=True,
    )

    handler.setFormatter(formatter)
    LOGGER.addHandler(handler)
    return TIME_STAMP


# ==========================================================
# Rename Log
# ==========================================================
def set_serial_number(serial):

    """
    Rename

    TEMP_2026....

    to

    ABC123456_2026....
    """

    global LOG_FILE
    global TIME_STAMP
    global LOGGER

    if LOG_FILE is None:
        return

    if LOG_FILE.name.startswith(serial):
        return

    new_file = TEST_DIR / f"{serial}_{TIME_STAMP}.log"

    for h in LOGGER.handlers:
        h.flush()
        h.close()
        
    LOGGER.handlers.clear()
    LOG_FILE.rename(new_file)
    LOG_FILE = new_file
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=5_000_000,
        backupCount=5,
        encoding="utf-8",
        delay=True,
    )

    handler.setFormatter(formatter)
    LOGGER.addHandler(handler)

def current_log_file():
    return LOG_FILE



# ==========================================================
# Logging APIs
# ==========================================================
def log(level, message):

    level = level.upper()

    if level == "PASS":
        log_success(message)

    elif level == "FAIL":
        log_error(message)

    elif level == "ERROR":
        log_error(message)

    elif level == "WARNING":
        log_warning(message)

    elif level == "DEBUG":
        log_debug(message)

    else:
        log_info(message)


def log_info(message):
    _console("INFO", Fore.WHITE, message)
    _write("INFO", message)
    signals.log.emit(message, "INFO")


def log_success(message):
    _console("PASS", Fore.GREEN, message)
    _write("INFO", f"[PASS] {message}")
    signals.log.emit(message, "PASS")


def log_warning(message):
    _console("WARNING", Fore.YELLOW, message)
    _write("WARNING", message)
    signals.log.emit(message, "WARNING")


def log_error(message):
    _console("ERROR", Fore.RED, message)
    _write("ERROR", message)
    signals.log.emit(message, "ERROR")


def log_debug(message):
    _console("DEBUG", Fore.CYAN, message)
    _write("DEBUG", message)
    signals.log.emit(message, "DEBUG")




# ==========================================================
# Banner
# ==========================================================
def banner(title, color=Fore.YELLOW):

    border = "=" * 80

    # ---------------- Console ----------------
    print()
    print(color + Style.BRIGHT + border)
    print(color + Style.BRIGHT + border)
    print(color + Style.BRIGHT + title.center(80))
    print(color + Style.BRIGHT + border)
    print(color + Style.BRIGHT + border + Style.RESET_ALL)

    # ---------------- DUT Log ----------------
    _write("INFO", "")
    _write("INFO", border)
    _write("INFO", border)
    _write("INFO", title.center(80))
    _write("INFO", border)
    _write("INFO", border)
    _write("INFO", "")


# ==========================================================
# Section
# ==========================================================
def section(title, color=Fore.CYAN):

    if "PASS" in title.upper():
        color = Fore.GREEN

    elif "FAIL" in title.upper():
        color = Fore.RED

    border = "-" * 80

    # ---------------- Console ----------------
    print()
    print(color + Style.BRIGHT + border)
    print(color + Style.BRIGHT + title.center(80))
    print(color + Style.BRIGHT + border + Style.RESET_ALL)

    # ---------------- DUT Log ----------------
    _write("INFO", "")
    _write("INFO", border)
    _write("INFO", title.center(80))
    _write("INFO", border)
    _write("INFO", "")


