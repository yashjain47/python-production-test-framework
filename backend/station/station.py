from backend.execution.executor import Executor
from backend.execution.runtime import Runtime
from backend.execution.test_context import TestContext
from backend.models.station import Station
from backend.station.slot import DUTSlot, Slot


__all__ = [
    "Station",
    "Slot",
    "DUTSlot",
]



class DUTSlot:
    """
    Represents one DUT Slot.

    Each slot owns:
        Runtime
        Context
        Executor
    """

    def __init__(self, slot_id: int):

        self.slot_id = slot_id

        self.runtime = Runtime()
        self.context = TestContext()

        self.executor = Executor(
            runtime=self.runtime,
            context=self.context,
            slot=self
        )

        self.busy = False

    def start(self):

        self.busy = True
        self.executor.execute()

    def stop(self):

        self.executor.stop()
        self.busy = False

    @property
    def state(self):

        return self.runtime.state


class Station:

    """
    Production Station

    Can own 1~10 DUTs.
    """

    def __init__(self, dut_count=1):

        self.dut_count = dut_count

        self.slots = [
            DUTSlot(i + 1)
            for i in range(dut_count)
        ]

    def slot(self, number):

        return self.slots[number - 1]

    def idle_slots(self):

        return [
            slot
            for slot in self.slots
            if not slot.busy
        ]

    def busy_slots(self):

        return [
            slot
            for slot in self.slots
            if slot.busy
        ]