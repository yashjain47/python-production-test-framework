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

    def generate(self, report):

        # FILE TYPE CHECK
        if config_manager.csv_enabled:
            self.csv_path, self.csv_name = self.csv.generate(report, "reports/csv")
        
        if config_manager.excel_enabled:
            self.excel_path, self.excel_name = self.excel.generate(report,"reports/excel")



report_manager = ReportManager()