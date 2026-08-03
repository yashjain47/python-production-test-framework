from instruments.common.base_instrument import BaseInstrument


class FakePSU(BaseInstrument):

    def power_on(self):
        return True

    def power_off(self):
        return True

    def set_voltage(self, voltage):
        return True
    
    def disconnect(self):
        return True
    
    def connect(self):
        return True