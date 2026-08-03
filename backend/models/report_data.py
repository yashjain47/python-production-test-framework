from dataclasses import dataclass, field

from datetime import datetime

from backend.models.test_result import TestResult


@dataclass
class ReportData:

    station_id: str
    station_name: str

    operator_id: str

    serial_number: str
    model: str
    batch: str

    overall_result: str

    start_time: datetime
    end_time: datetime
    execution_time: str

    software_version: str = "1.0"

    test_results: list[TestResult] = field(default_factory=list)