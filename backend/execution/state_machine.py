from enum import Enum
from backend.logging.logger import *
from communication.signals import signals

class AppState(Enum):

    IDLE = "IDLE"
    OPERATOR_READY = "OPERATOR_READY"
    DUT_READY = "DUT_READY"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    STOPPING = "STOPPING"
    FINISHED = "FINISHED"
    ERROR = "ERROR"


class StateMachine:


    def __init__(self):
        self._state = AppState.IDLE

    @property
    def current_state(self):
        return self._state

    def change_state(self, new_state: AppState):
        if self._state == new_state:
            return

        old_state = self._state
        self._state = new_state
        signals.status.emit(new_state.value)
        log("INFO",  f"STATE : {old_state.value} → {new_state.value}")
        


    def is_running(self):
        return self.current_state == AppState.RUNNING


state_machine = StateMachine()