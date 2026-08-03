from backend.station.slot import Slot
from backend.execution.executor import Executor
from backend.execution.runtime import Runtime
from backend.execution.test_context import TestContext


class StationManager:

    def __init__(self, station):

        self.station = station
        self.slots = []

        self.create_slots()


    def create_slots(self):

        self.slots.clear()

        for slot in self.station.slots:

            runtime = Runtime()

            context = TestContext()

            context.station = self.station
            context.slot = slot

            executor = Executor(
                runtime=runtime,
                context=context,
                slot=slot
            )

            slot.runtime = runtime
            slot.context = context
            slot.executor = executor

            self.slots.append(slot)


    def slot(self, number):

        return self.slots[number-1]


    def start_slot(self, number):

        self.slot(number).executor.execute()


    def stop_slot(self, number):

        self.slot(number).executor.stop()


    def pause_slot(self, number):

        self.slot(number).executor.pause()


    def resume_slot(self, number):

        self.slot(number).executor.resume()