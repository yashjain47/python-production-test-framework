from pathlib import Path
from openpyxl import Workbook
from backend.report.report_utils import ReportUtils


class ExcelReport:

    def generate(self, report, folder):

        ReportUtils.create_folder(folder)
        wb = Workbook()
        ws = wb.active
        ws.title = "Results"

        ws.append(["Serial", str(report.serial_number)])
        ws.append(["Model", str(report.model)])
        ws.append(["Batch", str(report.batch)])
        ws.append(["Operator", str(report.operator_id)])
        ws.append(["Station ID", str(report.station_id)])
        ws.append(["Station Name", str(report.station_name)])
        ws.append(["Result", str(report.overall_result)])
        ws.append(["Execution Time", str(report.execution_time)])
        ws.append([])

        ws.append([
            "TestCase",
            "Result",
            "Reference",
            "Actual",
            "Unit",
            "Output",
            "TestLogs"
        ])

        for item in report.test_results:

            ws.append([
                item.test_name,
                item.test_result,
                item.reference_value,
                item.actual_value,
                "",
                item.test_output,
                "\n".join(item.test_log)
            ])

        filename = ReportUtils.filename(report) + ".xlsx"
        filepath = Path(folder) / filename
        wb.save(filepath)

        return str(filepath.resolve()), str(filename)