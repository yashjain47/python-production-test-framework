from backend.health.health_check import FolderCheck, ServerCheck, StationCheck, InstrumentCheck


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