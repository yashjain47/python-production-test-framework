from __future__ import annotations

from typing import Any

from backend.models.dut import DUT


class Slot(DUT):
    """
    Backward-compatible station slot.

    A slot is represented by the same object as a DUT. It owns its runtime,
    context, executor, results and execution state.
    """

    def __init__(
        self,
        slot_id: int,
        **kwargs: Any,
    ):
        super().__init__(
            slot=int(slot_id),
            **kwargs,
        )

    def start(self) -> Any:
        if self.executor is None:
            raise RuntimeError(
                f"Executor is not configured for DUT slot {self.slot_id}."
            )

        execute = getattr(
            self.executor,
            "execute",
            None,
        )

        if callable(execute):
            return execute()

        raise RuntimeError(
            "Direct slot execution is unavailable. "
            "Use StationManager.start_slot() instead."
        )

    def pause(self) -> None:
        if self.executor is not None:
            pause = getattr(
                self.executor,
                "pause",
                None,
            )

            if callable(pause):
                pause()

    def resume(self) -> None:
        if self.executor is not None:
            resume = getattr(
                self.executor,
                "resume",
                None,
            )

            if callable(resume):
                resume()

    def stop(self) -> None:
        if self.executor is not None:
            stop = getattr(
                self.executor,
                "stop",
                None,
            )

            if callable(stop):
                stop()

    def abort(self) -> None:
        if self.executor is not None:
            abort = getattr(
                self.executor,
                "abort",
                None,
            )

            if callable(abort):
                abort()


DUTSlot = Slot