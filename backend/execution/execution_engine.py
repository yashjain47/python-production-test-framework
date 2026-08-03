from communication.signals import signals
from backend.logging.logger import *
from backend.execution.step_runner import StepRunner


class ExecutionEngine:

    def execute_step(self, step, function, context):

        retries = step.retry

        for attempt in range(retries):

            if step.delay_before > 0:

                elapsed = 0
                
                while elapsed < step.delay_before:

                    if not context.executor.wait(0.1):
                        return None

                    elapsed += 0.1

            log("INFO",  f"{step.name} Attempt {attempt + 1}")
        
            result = StepRunner.run( function=function, context=context, timeout=step.timeout)

            if result.test_result == "PASS":
                return result

            if attempt < retries:
                log("WARNING",f"Retrying {step.name}")

        return result