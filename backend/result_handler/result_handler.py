from backend.logging.logger import *
from communication.signals import signals


class ResultHandler:

    def __init__(self):
        self.results = []

    def clear(self):
        self.results.clear()

    def add_result(self, result):
        self.results.append(result)
        self.update_ui(result)

    def update_ui(self, result):

        # ---------- LOG ----------
        if result.test_log:

            level = (
                "PASS"
                if result.test_result == "PASS"
                else "FAIL"
                if result.test_result == "FAIL"
                else "INFO"
            )

            if result.test_log:
                if isinstance(result.test_log, list):
                    for message in result.test_log:
                        log(level, message)

                else:
                    log(level, str(result.test_log))

        # ---------- REALTIME ----------
        signals.test_result.emit(result)




result_handler = ResultHandler()