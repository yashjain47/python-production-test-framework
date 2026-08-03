from backend.startup.startup_models import CheckResult
from backend.config.config_manager import config_manager


class StationCheck:

    REQUIRED_FIELDS = [
        "station_id",
        "station_name",
        # "software_version"
    ]

    def run(self):

        try:

            data = config_manager.station()

            for field in self.REQUIRED_FIELDS:

                if field not in data:

                    return CheckResult(
                        name="Station",
                        status=False,
                        message=f"Missing : {field}"
                    )

                if str(data[field]).strip() == "":

                    return CheckResult(
                        name="Station",
                        status=False,
                        message=f"{field} Empty"
                    )

            return CheckResult(

                name="Station",
                status=True,
                message="Configuration OK"

            )

        except Exception as e:

            return CheckResult(

                name="Station",
                status=False,
                message=str(e)

            )