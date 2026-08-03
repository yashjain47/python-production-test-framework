from backend.health.folder_check import FolderCheck
from backend.health.server_check import ServerCheck
from backend.health.station_check import StationCheck
from backend.health.instrument_check import InstrumentCheck


class StartupChecker:

    def __init__(self):

        self.checks = [

            StationCheck(),
            FolderCheck(),
            ServerCheck(),
            InstrumentCheck(),
        ]


    def run(self):

        results = []
        for check in self.checks:

            results.append(check.run())

        return results