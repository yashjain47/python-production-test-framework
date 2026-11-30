
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from backend.execution.test_result import TestResult


@dataclass
class ReportData:

    station_id: str
    station_name: str

    operator_id: str

    serial_number: str
    model: str
    batch: str

    overall_result: str

    start_time: datetime | None
    end_time: datetime | None
    execution_time: str

    software_version: str = "1.0"

    test_results: list[TestResult] = field(default_factory=list)

    slot_id: int = 1
