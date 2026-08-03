from backend.logging.logger import *
from backend.workers.base_worker import BaseWorker
from backend.logging.logger import get_logger
from communication.signals import signals

logger = get_logger(__name__)

import traceback

class TestWorker(BaseWorker):

    def __init__(self, executor):
        super().__init__()
        self.executor = executor


    def run(self):

        logger.info("Test Worker Started")

        try:
            self.executor.execute()

        except ModuleNotFoundError as e:

            missing_module = e.name
            log("ERROR", f"MODULE NOT FOUND : {missing_module}")
            signals.final_status.emit("FAIL")
            signals.status.emit("FAIL")
            

        except Exception as e:

            log("INFO",  "\n" + "="*80)
            log("INFO",  "EXCEPTION INSIDE WORKER")
            traceback.print_exc()
            log("INFO",  "="*80 + "\n")

            log("ERROR", f"Error : {e}")
            signals.final_status.emit("FAIL")
            signals.status.emit("FAIL")
            
            logger.exception(e)
            self.error.emit(str(e))

        finally:

            logger.info("Test Worker Finished")
            self.finished.emit()