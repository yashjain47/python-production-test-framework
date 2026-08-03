from communication.signals import signals
from instruments.common.instrument_manager import instrument_manager

from backend.logging.logger import *
from backend.execution.state_machine import state_machine, AppState
from backend.thread_manager import thread_manager
from backend.workers.test_worker import TestWorker
from backend.execution.executor import Executor
from backend.execution.runtime.runtime_context import RuntimeContext
from backend.station.station_manager import StationManager


class TestManager:

    def __init__(self):

        # Create Executor
        self.runtime = RuntimeContext()
        self.station_manager = StationManager(self.station)


        # Worker reference
        self.worker = None

        # Connect UI signals
        signals.start_test.connect(self.start_test)
        signals.stop_test.connect(self.stop_test)

        # Pause transition lock
        self.pause_transition = False


    def start_test(self):

        if self.worker is not None:
            log("WARNING","Test Already Running")
            return

        self.runtime.reset()

        instrument_manager.connect_all()

        log("INFO", "Starting Test")
        log("INFO", "All instruments connected")

        state_machine.change_state(AppState.RUNNING)

        # Create Worker
        self.worker = TestWorker(self.station_manager)

        # Connect Worker Signals BEFORE starting thread
        self.worker.progress.connect(signals.progress.emit)
        self.worker.error.connect(signals.error.emit)
        self.worker.finished.connect(self.test_finished)

        # Start Worker Thread
        thread_manager.start_worker("production_test", self.worker)


    def stop_test(self):

        if self.pause_transition:
            return

        self.pause_transition = True

        try:

            if state_machine.current_state == AppState.RUNNING:
                signals.status.emit("PAUSED")
                self.station_manager.pause_slot(1)
                state_machine.change_state(AppState.PAUSED)

            elif state_machine.current_state == AppState.PAUSED:
                signals.status.emit("RUNNING")
                self.station_manager.resume_slot(1)
                state_machine.change_state(AppState.RUNNING)

        finally:
            self.pause_transition = False


    def test_finished(self):

        self.worker = None
        log("INFO",  "Test Finished")
        state_machine.change_state(AppState.FINISHED)

