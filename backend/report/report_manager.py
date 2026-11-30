
from pathlib import Path

from backend.logging.logger import log
from backend.report.csv_report import CSVReport
from backend.report.excel_report import ExcelReport
from backend.config.config_manager import config_manager



class ReportManager:

    def __init__(self):

        self.csv = CSVReport()
        self.excel = ExcelReport()

        self.csv_name = ""
        self.csv_path = ""

        self.excel_name = ""
        self.excel_path = ""

    def _output_directory(self):

        configured_folder = config_manager.output_folder()

        configured_folder = str(configured_folder or "Reports").strip()

        if not configured_folder:
            configured_folder = "Reports"

        folder = Path(configured_folder)

        if not folder.is_absolute():
            project_root = (Path(__file__).resolve().parents[2])
            folder = project_root / folder

        return folder

    def generate(self, report):

        settings = config_manager.reports()
        output_folder = (self._output_directory())
        generated_files = []

        # -------------------------
        # CSV
        # -------------------------
        if settings.get("csv", False):

            csv_folder = output_folder / "CSV"
            self.csv_path, self.csv_name = (self.csv.generate(report, csv_folder))
            generated_files.append(self.csv_path)


        # -------------------------
        # EXCEL
        # -------------------------
        if settings.get("excel", False):

            excel_folder = output_folder / "Excel"
            self.excel_path, self.excel_name = (self.excel.generate(report, excel_folder))
            generated_files.append(self.excel_path)

        if generated_files:

            for filepath in generated_files:
                log("INFO", f"Report generated: {filepath}",)

        else:
            log("INFO", "Report generation disabled in settings.")

        return generated_files


report_manager = ReportManager()
