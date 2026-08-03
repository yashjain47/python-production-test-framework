from pathlib import Path
from datetime import datetime


class ReportUtils:

    @staticmethod
    def filename(report):

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        return (
            f"{report.serial_number}_"
            f"{timestamp}_"
            f"{report.overall_result}"
        )

    @staticmethod
    def create_folder(folder):

        Path(folder).mkdir(
            parents=True,
            exist_ok=True
        )