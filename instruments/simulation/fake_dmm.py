import random
from instruments.common.base_instrument import BaseInstrument


class FakeDMM(BaseInstrument):

    def connect(self):
        return True

    def identify(self):
        return "Fake Keithley 2000"

    def measure_voltage(self):
        return round(
            random.uniform(11.95,12.05),
            2
        )

    def measure_current(self):
        return round(
            random.uniform(1.45,1.60),
            2
        )
    

    def disconnect(self):
        return True