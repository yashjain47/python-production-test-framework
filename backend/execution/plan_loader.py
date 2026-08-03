import json
from backend.execution.models import Stage
from backend.execution.models import TestCase


# TODO
# PlanValidator will be added later.

class PlanLoader:

    def __init__(self, filename):

        self.filename = filename
        self.stages = []
        self.load()


    def load(self):

        with open(self.filename, "r") as f:
            data = json.load(f)

        # PlanValidator.validate(data)
        self.stages.clear()

        for stage_data in data["stages"]:

            stage = Stage(

                name=stage_data["stage"],

                enabled=stage_data.get(
                    "enabled",
                    True
                ),

                stop_on_fail=stage_data.get(
                    "stop_on_fail",
                    True
                )
            )

            for tc in stage_data["tests"]:

                test = TestCase(

                    name=tc["name"],
                    enabled=tc.get("enabled", True),
                    retry=tc.get("retry", 0),
                    timeout=tc.get("timeout", 60),
                    exit_if_fail=tc.get("exit_if_fail", False),
                    mac_required=tc.get("mac_required", False),
                    critical=tc.get("critical", True),
                    delay_before=tc.get("delay_before", 0),
                    report=tc.get("report", True),
                    log_level=tc.get("log_level", "INFO"),
                    instrument=tc.get("instrument",""),
                    parameters=tc.get("parameters", {}),
                )

                stage.tests.append(test)

            self.stages.append(stage)


    def enabled_steps(self):

        steps = []

        for stage in self.stages:

            if not stage.enabled:
                continue

            for test in stage.tests:

                if test.enabled:
                    steps.append(test)

        return steps