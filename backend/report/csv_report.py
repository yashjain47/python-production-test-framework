import csv
from pathlib import Path
from backend.report.report_utils import ReportUtils


class CSVReport:

    def generate(self, report, folder):

        ReportUtils.create_folder(folder)
        filename = ReportUtils.filename(report) + ".csv"
        filepath = Path(folder) / filename

        with open(filepath, "w", newline="") as file:

            writer = csv.writer(file)

            writer.writerow(["Serial Number", str(report.serial_number)])
            writer.writerow(["Model", str(report.model)])
            writer.writerow(["Batch", str(report.batch)])
            writer.writerow(["Operator", str(report.operator_id)])
            writer.writerow(["Station ID", str(report.station_id)])
            writer.writerow(["Station Name", str(report.station_name)])
            writer.writerow(["Result", str(report.overall_result)])
            writer.writerow(["Execution Time", str(report.execution_time)])
            writer.writerow([])

            writer.writerow([
                "TestCase",
                "Result",
                "Reference",
                "Actual",
                "Unit",
                "TestLogs"
            ])

            for item in report.test_results:

                writer.writerow([
                    item.test_name,
                    item.test_result,
                    item.reference_value,
                    item.actual_value,
                    "",
                    item.test_output,
                    "\n".join(item.test_log)
                ])


        return str(filepath.resolve()), str(filename)