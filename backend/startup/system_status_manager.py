from communication.signals import signals
from backend.models.instruments import InstrumentType
from backend.models.system_states import SystemState


class SystemStatusManager:

    def __init__(self):

        self.status = {

            InstrumentType.DMM.value: SystemState.UNUSED,
            InstrumentType.PSU.value: SystemState.UNUSED,
            InstrumentType.RELAY.value: SystemState.UNUSED,
            InstrumentType.MES.value: SystemState.UNUSED,
        }

    # -----------------------------------------------------

    def reset(self):

        for key in self.status:
            self.status[key] = SystemState.UNUSED

        self.update()

    # -----------------------------------------------------

    def load_plan(self, steps):

        self.reset()

        required = set()

        for step in steps:

            if step.instrument:
                required.add(step.instrument)

        for instrument in required:
            self.status[instrument] = SystemState.CHECKING

        self.update()

    # -----------------------------------------------------

    def connected(self, instrument):

        self.status[instrument] = SystemState.CONNECTED
        self.update()

    # -----------------------------------------------------

    def disconnected(self, instrument):

        self.status[instrument] = SystemState.DISCONNECTED
        self.update()

    # -----------------------------------------------------

    def ready(self):

        for value in self.status.values():

            if value in ( SystemState.CHECKING, SystemState.DISCONNECTED,):
                return False

        return True

    # -----------------------------------------------------

    def update(self):

        signals.system_status_changed.emit(self.status.copy())

        if self.ready():
            signals.system_ready.emit()
        else:
            signals.system_not_ready.emit()


system_status_manager = SystemStatusManager()