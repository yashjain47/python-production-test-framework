from communication.signals import signals

from backend.logging.logger import *
from backend.startup.startup_checker import StartupChecker


class StartupManager:

    def __init__(self):

        self.checker = StartupChecker()

    def start(self):

        results = self.checker.run()
        system_ready = True

        for item in results:

            signals.startup_progress.emit(item.name)
            if item.status:
                log("INFO",  f"{item.name} : {item.message}")
            else:
                log("ERROR", f"{item.name} : {item.message}")

            if not item.status:
                system_ready = False

        if system_ready:
            signals.system_ready.emit()
        else:
            signals.system_not_ready.emit()
        





             