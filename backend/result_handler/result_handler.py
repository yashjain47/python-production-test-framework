from __future__ import annotations

from threading import RLock
from typing import Any

from backend.execution.test_result import (
    TestResult,
    TestStatus,
)

from communication.signals import signals


class ResultHandler:

    def __init__(self):

        self._lock = RLock()

        self.results: list[
            TestResult
        ] = []

        self.results_by_slot: dict[
            int,
            list[TestResult],
        ] = {}

    # ---------------------------------------------------------
    # Clear
    # ---------------------------------------------------------

    def clear(
        self,
        slot_id: int | None = None,
    ) -> None:

        with self._lock:

            if slot_id is None:

                self.results.clear()

                self.results_by_slot.clear()

                return

            slot_id = int(
                slot_id
            )

            slot_results = (
                self.results_by_slot.pop(
                    slot_id,
                    [],
                )
            )

            if slot_results:

                self.results = [

                    result

                    for result
                    in self.results

                    if result.slot_id
                    != slot_id
                ]

    # ---------------------------------------------------------
    # Add result
    # ---------------------------------------------------------

    def add_result(
        self,
        result: TestResult,
    ) -> None:

        if not isinstance(
            result,
            TestResult,
        ):

            raise TypeError(
                "ResultHandler accepts "
                "TestResult objects only."
            )

        with self._lock:

            self.results.append(
                result
            )

            self.results_by_slot.setdefault(
                result.slot_id,
                [],
            ).append(
                result
            )

        self.update_ui(
            result
        )

    # ---------------------------------------------------------
    # Update UI
    # ---------------------------------------------------------

    def update_ui(
        self,
        result: TestResult,
    ) -> None:

        level = (
            "PASS"
            if result.test_result
            == TestStatus.PASS.value

            else "FAIL"
            if result.test_result
            in {
                TestStatus.FAIL.value,
                TestStatus.ERROR.value,
                TestStatus.TIMEOUT.value,
                TestStatus.ABORT.value,
            }

            else "INFO"
        )

        # -----------------------------------------------------
        # Test logs
        # -----------------------------------------------------

        for message in (
            result.test_log
            or []
        ):

            signals.slot_log.emit(
                {
                    "slot_id":
                        result.slot_id,

                    "level":
                        level,

                    "message":
                        str(message),

                    "test_name":
                        result.test_name,
                }
            )

        # -----------------------------------------------------
        # Test result / realtime values
        # -----------------------------------------------------

        signals.test_result.emit(
            result.to_dict()
        )

    # ---------------------------------------------------------
    # Slot results
    # ---------------------------------------------------------

    def get_slot_results(
        self,
        slot_id: int,
    ) -> list[TestResult]:

        with self._lock:

            return list(
                self.results_by_slot.get(
                    int(slot_id),
                    [],
                )
            )

    # ---------------------------------------------------------
    # Last result
    # ---------------------------------------------------------

    def last_result(
        self,
        slot_id: int | None = None,
    ) -> TestResult | None:

        with self._lock:

            if slot_id is None:

                if not self.results:
                    return None

                return self.results[-1]

            slot_results = (
                self.results_by_slot.get(
                    int(slot_id),
                    [],
                )
            )

            if not slot_results:
                return None

            return slot_results[-1]

    # ---------------------------------------------------------
    # Summary
    # ---------------------------------------------------------

    def slot_summary(
        self,
        slot_id: int,
    ) -> dict[str, Any]:

        results = (
            self.get_slot_results(
                slot_id
            )
        )

        passed = sum(
            1
            for result in results
            if result.test_result
            == TestStatus.PASS.value
        )

        failed = sum(
            1
            for result in results
            if result.failed
        )

        skipped = sum(
            1
            for result in results
            if result.test_result
            == TestStatus.SKIP.value
        )

        return {

            "slot_id":
                int(slot_id),

            "total":
                len(results),

            "pass":
                passed,

            "fail":
                failed,

            "skip":
                skipped,
        }


result_handler = ResultHandler()