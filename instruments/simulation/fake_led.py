import random
from instruments.common.base_instrument import BaseInstrument


class FakeLED(BaseInstrument):

    def measure_flux(self):
        return random.randint(300,320)
    
    def disconnect(self):
        return True
    
    def connect(self):
        return True