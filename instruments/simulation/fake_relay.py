from instruments.common.base_instrument import BaseInstrument


class FakeRELAY(BaseInstrument):

    def on(self):
        return True
    
    def disconnect(self):
        return True
    
    def connect(self):
        return True