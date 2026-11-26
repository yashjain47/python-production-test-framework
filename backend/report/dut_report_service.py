from __future__ import annotations

from pathlib import Path
from typing import Any

from backend.models.dut import DUT


class DUTReportService:
    """
    Builds report payloads for an individual DUT.

    The service does not generate Excel/CSV itself.
    It only prepares a clean DUT-specific payload
    that existing report generators can consume.
    """

    def build_payload(
        self,
        dut: DUT,
    ) -> dict[str, Any]:

        return {
            "slot_id": dut.slot_id,

            "serial_number": (
                dut.serial
            ),

            "model": (
                dut.model
            ),

            "batch": (
                dut.batch
            ),

            "overall_result": (
                dut.overall_result
            ),

            "status": (
                dut.status
            ),

            "progress": (
                dut.progress
            ),

            "current_step": (
                dut.current_step
            ),

            "start_time": (
                dut.runtime.start_time
                if hasattr(
                    dut.runtime,
                    "start_time",
                )
                else None
            ),

            "end_time": (
                dut.runtime.end_time
                if hasattr(
                    dut.runtime,
                    "end_time",
                )
                else None
            ),

            "execution_time": (
                dut.runtime.execution_time
            ),

            "results": [
                result.to_dict()
                if hasattr(
                    result,
                    "to_dict",
                )
                else result
                for result
                in dut.results
            ],

            "fail_testcases": list(
                dut.fail_testcases
            ),

            "fail_logs": list(
                dut.fail_logs
            ),

            "live_values": dict(
                dut.live_values
            ),

            "extras": dict(
                dut.extras
            ),
        }

    def build_filename(
        self,
        dut: DUT,
        extension: str,
        timestamp: str,
    ) -> str:

        serial = (
            dut.serial.strip()
            or f"DUT_{dut.slot_id}"
        )

        extension = (
            extension.strip()
            .lstrip(".")
        )

        return (
            f"{serial}"
            f"_SLOT_{dut.slot_id}"
            f"_{timestamp}."
            f"{extension}"
        )

    def report_path(
        self,
        directory: str | Path,
        dut: DUT,
        extension: str,
        timestamp: str,
    ) -> Path:

        directory = Path(
            directory
        )

        directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        return (
            directory
            / self.build_filename(
                dut=dut,
                extension=extension,
                timestamp=timestamp,
            )
        )