from instruments.simulation.fake_dmm import FakeDMM
from instruments.simulation.fake_psu import FakePSU
from instruments.simulation.fake_led import FakeLED
from instruments.simulation.fake_relay import FakeRELAY

from backend.models.instruments import InstrumentType
from backend.startup.system_status_manager import system_status_manager

class InstrumentManager:

    def __init__(self):

        self.dmm = FakeDMM()
        self.psu = FakePSU()
        self.led = FakeLED()
        self.relay = FakeRELAY()
        

    def connect_all(self):

        self.dmm.connect()
        self.psu.connect()
        self.led.connect()


    def disconnect_all(self):

        self.dmm.disconnect()
        self.psu.disconnect()
        self.led.disconnect()


instrument_manager = InstrumentManager()



