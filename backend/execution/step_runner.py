import threading
import queue
import time
import traceback

from backend.models.test_result import TestResult
from backend.logging.logger import get_logger

logger = get_logger(__name__)


class StepRunner:

    @staticmethod
    def run(function, context, timeout):

        result_queue = queue.Queue()

        def worker():

            start = time.perf_counter()

            try:

                result = function(context)

                if not isinstance(result, TestResult):
                    raise TypeError(f"{function.__name__} must return TestResult")

            except Exception as e:

                logger.exception(e)
                result = TestResult(function.__name__)
                result.test_result = "ERROR"
                result.error_message = str(e)
                result.add_log(traceback.format_exc())

            finally:

                result.execution_time = round(time.perf_counter() - start, 3)
                result_queue.put(result)


        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
        thread.join(timeout)

        if thread.is_alive():
            result = TestResult(function.__name__)
            result.test_result = "TIMEOUT"
            result.error_message = (f"Timeout after {timeout} sec")
            result.add_log(f"Execution Timeout ({timeout}s)")

            return result

        return result_queue.get()