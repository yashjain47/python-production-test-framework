from pathlib import Path
from app.status_led import StatusLED


class PrecheckLEDs:

    def __init__(self, window):

        self.window = window
        self.led = StatusLED()
        root = Path(__file__).parents[1]
        self.gif = root / "resources" / "gifs"

    def gray(self, label):
        self.led.set(label, str(self.gif / "gray.gif"))

    def green(self, label):
        self.led.set(label, str(self.gif / "green.gif"))

    def yellow(self, label):
        self.led.set(label, str(self.gif / "yellow.gif"))

    def red(self, label):
        self.led.set(label, str(self.gif / "red.gif"))

    def blue(self, label):
        self.led.set(label, str(self.gif / "blue.gif"))

    def loading(self, label):
        self.led.set(label, str(self.gif / "loading.gif"))

    def success(self, label):
        self.led.set(label, str(self.gif / "success.gif"))

    def failed(self, label):
        self.led.set(label, str(self.gif / "failed.gif"))