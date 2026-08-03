from backend.startup.startup_models import CheckResult


class InstrumentCheck:

    def run(self):

        try:

            # Later

            return CheckResult(
                "Instruments",
                True,
                "Ready"
            )

        except Exception:

            return CheckResult(
                "Instruments",
                False,
                "Not Found"
            )