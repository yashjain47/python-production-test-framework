
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, PatternFill, Alignment

from backend.report.report_utils import ReportUtils


class ExcelReport:

    def generate(self, report, folder):

        folder = ReportUtils.create_folder(folder)

        wb = Workbook()

        ws = wb.active
        ws.title = "Test Results"

        # -------------------------
        # DUT SUMMARY
        # -------------------------

        summary = [
            ["Production Test Report", ""],
            ["Serial Number", report.serial_number],
            ["DUT Slot", report.slot_id],
            ["Model", report.model],
            ["Batch", report.batch],
            ["Operator", report.operator_id],
            ["Station ID", report.station_id],
            ["Station Name", report.station_name],
            ["Overall Result", report.overall_result],
            ["Start Time", report.start_time],
            ["End Time", report.end_time],
            ["Execution Time", report.execution_time],
            ["Software Version", report.software_version],
        ]

        for row in summary:
            ws.append(row)

        ws.append([])

        headers = [
            "TestCase",
            "Result",
            "Reference",
            "Actual",
            "Output",
            "Error",
            "TestLogs",
            "Attempt",
            "Execution Time (s)",
        ]

        ws.append(headers)

        # -------------------------
        # TEST RESULTS
        # -------------------------

        for item in report.test_results:

            logs = item.test_log or []

            if isinstance(logs, str):
                logs = [logs]

            ws.append([
                item.test_name,
                item.test_result,
                item.reference_value,
                item.actual_value,
                item.test_output,
                item.error_message,
                "\n".join(str(log) for log in logs),
                item.attempt,
                item.execution_time,
            ])

        # -------------------------
        # FORMATTING
        # -------------------------

        header_row = len(summary) + 2

        for cell in ws[header_row]:

            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(fill_type="solid", fgColor="1F4E78")
            cell.alignment = Alignment(vertical="center", wrap_text=True)

        result_column = 2

        for row in range(header_row + 1, ws.max_row + 1):

            result_cell = ws.cell(row=row, column=result_column)

            result = str(result_cell.value or "").upper()

            if result == "PASS":
                result_cell.fill = PatternFill(fill_type="solid", fgColor="C6EFCE")

            elif result in {"FAIL", "ERROR", "TIMEOUT", "ABORT"}:
                result_cell.fill = PatternFill(fill_type="solid", fgColor="FFC7CE")

        # -------------------------
        # COLUMN WIDTHS
        # -------------------------

        widths = {
            1: 25,
            2: 15,
            3: 25,
            4: 25,
            5: 30,
            6: 35,
            7: 60,
            8: 12,
            9: 20,
        }

        for column, width in widths.items():

            ws.column_dimensions[get_column_letter(column)].width = width

        ws.freeze_panes = f"A{header_row + 1}"
        ws.auto_filter.ref = (f"A{header_row}:I{ws.max_row}")

        filename = (ReportUtils.filename(report) + ".xlsx")
        filepath = folder / filename

        wb.save(filepath)
        return (str(filepath.resolve()), filename,)
