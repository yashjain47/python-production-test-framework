
import re
from pathlib import Path
from datetime import datetime


class ReportUtils:

    @staticmethod
    def filename(report):

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        serial = str(report.serial_number or f"DUT_{report.slot_id}")

        serial = re.sub(r'[<>:"/\\|?*]', "_", serial)

        result = str(report.overall_result or "UNKNOWN").upper()
        return (f"{serial}_SLOT_{report.slot_id}_{timestamp}_{result}")

    @staticmethod
    def create_folder(folder):
        path = Path(folder)
        path.mkdir(parents=True, exist_ok=True,)
        return path
