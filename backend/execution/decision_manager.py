from enum import Enum


class Decision(Enum):

    CONTINUE = "CONTINUE"
    STOP_PLAN = "STOP_PLAN"
    ABORT = "ABORT"


class DecisionManager:

    @staticmethod
    def evaluate(step, result, runtime):

        if runtime.stop:
            return Decision.ABORT

        if result.test_result == "PASS":
            return Decision.CONTINUE
        
        if result.test_result == "TIMEOUT":

            if step.exit_if_fail:
                return Decision.STOP_PLAN

            return Decision.CONTINUE

        if step.exit_if_fail:
            return Decision.STOP_PLAN

        return Decision.CONTINUE