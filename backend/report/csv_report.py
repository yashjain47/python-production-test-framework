
import csv
from pathlib import Path

from backend.report.report_utils import ReportUtils


class CSVReport:

    def generate(self, report, folder):

        folder = ReportUtils.create_folder(folder)
        filename = (ReportUtils.filename(report) + ".csv")

        filepath = folder / filename

        with filepath.open("w", newline="", encoding="utf-8-sig") as file:

            writer = csv.writer(file)

            # DUT summary
            writer.writerow(["Serial Number", report.serial_number])
            writer.writerow(["Slot", report.slot_id])
            writer.writerow(["Model", report.model])
            writer.writerow(["Batch", report.batch])
            writer.writerow(["Operator", report.operator_id])
            writer.writerow(["Station ID", report.station_id])
            writer.writerow(["Station Name", report.station_name])
            writer.writerow(["Result", report.overall_result])
            writer.writerow(["Start Time", report.start_time])
            writer.writerow(["End Time", report.end_time])
            writer.writerow(["Execution Time", report.execution_time])
            writer.writerow(["Software Version", report.software_version])
            writer.writerow([])

            # Testcase results
            writer.writerow([
                "TestCase",
                "Result",
                "Reference",
                "Actual",
                "Output",
                "Error",
                "TestLogs",
                "Attempt",
                "Execution Time (s)",
            ])

            for item in report.test_results:

                logs = item.test_log or []

                if isinstance(logs, str):
                    logs = [logs]

                writer.writerow([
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

        return (str(filepath.resolve()), filename,)
