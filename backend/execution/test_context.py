from __future__ import annotations

import time
from typing import Any

from backend.execution.context_models import (
    OperatorContext,
    StationContext,
)

from backend.execution.runtime.runtime_context import (
    RuntimeContext,
)

from backend.logging.logger import log
from backend.models.dut import DUT

from instruments.common.instrument_manager import (
    instrument_manager,
)


class TestContext:
    """
    Objects exposed to one test script
    for one DUT slot.
    """

    def __init__(
        self,
        slot_id: int = 1,
        runtime: RuntimeContext | None = None,
        dut: DUT | None = None,
        station: Any = None,
        operator: OperatorContext | None = None,
        instruments: Any = None,
    ):

        self.slot_id = int(
            slot_id
        )

        self.runtime = (
            runtime
            or RuntimeContext(
                slot_id=self.slot_id
            )
        )

        self.dut = (
            dut
            or DUT(
                slot=self.slot_id
            )
        )

        self.station = (
            station
            or StationContext()
        )

        self.operator = (
            operator
            or OperatorContext()
        )

        self.instruments = (
            instruments
            or instrument_manager
        )

        self.executor: Any = None
        self.slot: Any = None

        self.results: list[Any] = []

        self.start_time = None
        self.end_time = None

        self.execution_time: str = (
            "00:00:00"
        )

    def bind_executor(
        self,
        executor: Any,
        slot: Any = None,
    ) -> None:

        self.executor = executor
        self.slot = slot

    def measure_with_retry(
        self,
        instrument: Any,
        function: str,
        *args: Any,
        retries: int | None = None,
        retry_delay: float | None = None,
        **kwargs: Any,
    ) -> Any:

        configured_retries = int(
            self.runtime.execution.get(
                "measurement_retry",
                2,
            )
        )

        configured_delay = float(
            self.runtime.execution.get(
                "retry_delay",
                1,
            )
        )

        max_retries = (
            configured_retries
            if retries is None
            else max(
                0,
                int(retries),
            )
        )

        delay = (
            configured_delay
            if retry_delay is None
            else max(
                0.0,
                float(retry_delay),
            )
        )

        method = getattr(
            instrument,
            function,
            None,
        )

        if (
            method is None
            or not callable(method)
        ):

            raise AttributeError(
                f"{type(instrument).__name__}."
                f"{function}() is not available."
            )

        last_error: Exception | None = None

        for attempt in range(
            max_retries + 1
        ):

            if (
                self.executor is not None
                and not self.executor.check_pause()
            ):
                return None

            try:

                value = method(
                    *args,
                    **kwargs,
                )

                if value is not None:
                    return value

                last_error = RuntimeError(
                    f"{type(instrument).__name__}."
                    f"{function}() returned None."
                )

            except Exception as exc:

                last_error = exc

                log(
                    "ERROR",
                    (
                        f"[DUT {self.slot_id}] "
                        f"Measurement error: {exc}"
                    ),
                )

            if attempt < max_retries:

                log(
                    "WARNING",
                    (
                        f"[DUT {self.slot_id}] "
                        f"Measurement retry "
                        f"{attempt + 1}/"
                        f"{max_retries}"
                    ),
                )

                if self.executor is not None:

                    if not self.executor.wait(
                        delay
                    ):
                        return None

                elif delay:

                    time.sleep(delay)

        if last_error is not None:
            raise last_error

        return None

    def reset(
        self,
        clear_operator: bool = False,
    ) -> None:

        self.results.clear()

        self.start_time = None
        self.end_time = None

        self.execution_time = (
            "00:00:00"
        )

        self.dut.reset(
            clear_identity=True
        )

        self.runtime.reset()

        if clear_operator:
            self.operator.reset()


test_context = TestContext(
    slot_id=1
)
