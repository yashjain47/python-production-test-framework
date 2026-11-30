
import re
from typing import Any
from pathlib import Path
from threading import RLock
from datetime import datetime


class SlotLogManager:
    """
    Writes testcase logs into independent per-DUT log files.

    One application session creates one log file per DUT slot.
    The files are safe for parallel execution and Windows filenames.

    Example:
        Logs/test_logs/
            ABC123_SLOT_1_20261126_151530.log
            XYZ789_SLOT_2_20261126_151530.log
    """

    def __init__(self, log_directory: str | Path):
        self.log_directory = Path(log_directory)
        self.log_directory.mkdir(parents=True, exist_ok=True)

        self.session_timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._lock = RLock()
        self._slot_files: dict[int, tuple[str, Path]] = {}

    @staticmethod
    def _safe_filename(value: str):
        value = str(value or "").strip()
        value = re.sub(r'[<>:"/\\|?*]', "_", value)
        value = re.sub(r"\s+", "_", value)
        value = value.strip("._ ")

        return value or "UNKNOWN_SERIAL"

    
    def _get_file(self, slot_id: int, serial: str = ""):
        slot_id = int(slot_id)
        serial = str(serial or "").strip()

        cached = self._slot_files.get(slot_id)

        # Reuse the file only if this slot still has the same serial.
        if cached is not None and cached[0] == serial:
            return cached[1]

        safe_serial = self._safe_filename(serial or f"DUT_{slot_id}")
        filename = (f"{safe_serial}_SLOT_{slot_id}_{self.session_timestamp}.log")
        log_file = self.log_directory / filename
        self._slot_files[slot_id] = (serial, log_file)

        return log_file


    def write(self, *, slot_id: int, serial: str = "", test_name: str = "", attempt: int = 1, level: str = "INFO", message: Any = ""):
        """
        Write one testcase log entry.

        Returns the path of the DUT log file.
        """

        slot_id = int(slot_id)
        level = str(level or "INFO").upper()
        test_name = str(test_name or "TEST")
        attempt = max(1, int(attempt))
        message = str(message or "")

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]

        line = (
            f"{timestamp} | DUT {slot_id} | "
            f"SN: {serial or '-'} | "
            f"{test_name} | ATTEMPT {attempt} | "
            f"{level} | {message}\n"
        )

        with self._lock:
            log_file = self._get_file(slot_id=slot_id, serial=serial)

            with log_file.open("a", encoding="utf-8") as file:
                file.write(line)
                file.flush()

        return log_file

    # Compatibility helpers
    def info(self, slot_id, message, serial="", test_name=""):
        return self.write(
            slot_id=slot_id,
            serial=serial,
            test_name=test_name,
            level="INFO",
            message=message,
        )

    def warning(self, slot_id, message, serial="", test_name=""):
        return self.write(
            slot_id=slot_id,
            serial=serial,
            test_name=test_name,
            level="WARNING",
            message=message,
        )

    def error(self, slot_id, message, serial="", test_name=""):
        return self.write(
            slot_id=slot_id,
            serial=serial,
            test_name=test_name,
            level="ERROR",
            message=message,
        )

    def debug(self, slot_id, message, serial="", test_name=""):
        return self.write(
            slot_id=slot_id,
            serial=serial,
            test_name=test_name,
            level="DEBUG",
            message=message,
        )

    
    def get_file(self, slot_id: int):
        cached = self._slot_files.get(int(slot_id))

        if cached is None:
            return None

        return cached[1]


    def close_slot(self, slot_id: int):
        return None

    def close_all(self):
        return None
