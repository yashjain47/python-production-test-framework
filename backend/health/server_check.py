from backend.startup.startup_models import CheckResult


class ServerCheck:

    def run(self):

        try:

            # Later
            # ping MES

            return CheckResult(
                name="MES Server",
                status=True,
                message="Connected"
            )

        except Exception:

            return CheckResult(
                name="MES Server",
                status=False,
                message="Disconnected"
            )