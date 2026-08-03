import time
import threading
from pathlib import Path

from communication.signals import signals
from backend.server.server_client import mes
from backend.logging.logger import *
from backend.report.report_models import ReportData
from backend.report.report_manager import report_manager
from backend.config.config_manager import config_manager
from backend.models.instruments import InstrumentType
from backend.execution.plan_loader import PlanLoader
from backend.execution.step_discovery import StepDiscovery
from backend.execution.execution_engine import ExecutionEngine
from backend.execution.validation_manager import ValidationManager
from backend.execution.decision_manager import (Decision, DecisionManager)
from backend.result_handler.result_handler import result_handler
from backend.startup.system_status_manager import system_status_manager


logger = get_logger(__name__)


class Executor:

    def __init__(self, runtime, context, slot):

        self.runtime = runtime
        self.context = context
        self.slot = slot

        self._running = False

        self._pause_event = threading.Event()
        self._pause_event.set()

        self.engine = ExecutionEngine()

        plan = (
            Path(__file__).resolve().parents[2]
            / "testplans"
            / "production.json"
        )

        self.loader = PlanLoader(plan)

        self.steps = self.loader.enabled_steps()
        system_status_manager.load_plan(self.steps)

        self.check_required_instruments()



    def execute(self):

        try:
            # PASS/FAIL COUNT
            pass_ = 0
            fail_ = 0


            # HANDLING MULTIPLE THREADS
            self.runtime.stop = False
            self._pause_event.set()


            # LOADING PRODUCTION.JSON
            self.loader.load()
            self.steps = self.loader.enabled_steps()

            self._running = True
            self.context.executor = self
            self.context.slot = self.slot

            self.runtime.start()
            signals.final_status.emit("RUNNING")


            # PRE SERVER APIS & OFFLINE MODE CHECK
            if not config_manager.offline_mode():
                status = mes.PRE_APIS()
                if not status:
                    signals.status.emit("FAIL")
                    signals.final_status.emit("FAIL")
                    signals.test_finished.emit({"slot": self.slot.slot_id, "result": "FAIL",})
                    log("ERROR", "PRE APIS FAILED")
                    raise


            logger.info(f"[DUT {self.slot.slot_id}] Execution Started")

            signals.test_started.emit(self.slot.slot_id)
            signals.test_plan_loaded.emit(self.steps)

            total_steps = len(self.steps)


            for index, step in enumerate(self.steps):

                if not self.check_pause():
                    break

                self.runtime.current_step = step.name
                signals.current_step.emit({"slot": self.slot.slot_id, "step": step.name, })

                signals.status.emit("RUNNING")
                logger.info(f"[DUT {self.slot.slot_id}] Running {step.name}")

                function = StepDiscovery.load(step.name)
                if function is None:

                    logger.error(f"{step.name} not found")
                    log("ERROR", f"{step.name} not found.")
                    self.runtime.overall_result = False
                    break


                valid, reason = ValidationManager.validate(step)
                if not valid:

                    logger.error(reason)
                    log("ERROR", reason)
                    signals.status.emit("FAIL")
                    self.runtime.overall_result = False
                    break


                # CALLING THE FUNCTIONS/TESTCASES/STEPS 
                banner(step.name)    
                result = self.engine.execute_step(step=step, function=function, context=self.context)

                # SETTING THE TESTCASE NAME AS STEP NAME
                result.test_name = step.name
 

                if result is None:
                    self.runtime.overall_result = False
                    break


                self.runtime.results.append(result)
                self.context.results.append(result)
                result_handler.add_result(result)

                    
                signals.step_finished.emit({
                    "name": step.name,
                    "result": result.test_result
                })

                progress = int(((index + 1) / total_steps) * 100)

                signals.progress.emit({"slot": self.slot.slot_id, "progress": progress,})
                signals.status.emit({"slot": self.slot.slot_id, "status": result.test_result,})

                signals.current_progress.emit(index+1, total_steps)


                if result.test_result == "PASS":
                    log("PASS", f"{step.name} : {result.test_result}")
                else:
                    log("FAIL", f"{step.name} : {result.test_result}")


                
                # DECISION MANAGER (EXIT/STOP/FAIL)
                decision = DecisionManager.evaluate(step, result, self.runtime)


                if result.test_result != "PASS":
                    self.runtime.overall_result = False

                    # COLLECTING FAIL LOG AND TESTNAME
                    self.runtime.fail_testcase.append(result.test_name)
                    if len(result.error_message) != 0:
                        self.runtime.fail_log.append(result.error_message)
                    

                if decision == Decision.STOP_PLAN:
                    log("ERROR", "Execution stopped (Exit If Fail)")
                    break

                if decision == Decision.ABORT:
                    log("ERROR", "Execution Aborted")
                    break


            logger.info(f"[DUT {self.slot.slot_id}] Execution Finished")

            if self.runtime.overall_result:
                section("PASS")
                pass_ = 1
                signals.final_status.emit("PASS")
                signals.test_finished.emit({"slot": self.slot.slot_id, "result": "PASS",})

            else:
                fail_ = 1
                section("FAIL")
                signals.final_status.emit("FAIL")
                signals.test_finished.emit({"slot": self.slot.slot_id, "result": "FAIL",})
                    


        except Exception as e:

            logger.exception(e)
            signals.status.emit("ERROR")
            log("ERROR", f"ERROR [Executor] : {e}")
            raise


        finally:

            self._running = False
            self.runtime.finish()

            self.context.start_time = self.runtime.start_time
            self.context.end_time = self.runtime.end_time
            self.context.execution_time = self.runtime.execution_time


            data = {"pass" : pass_, "fail" : fail_}
            config_manager.update("station", data)



            # REPORT DATA COLLECTION   
            report = ReportData(

                slot=self.slot.slot_id,

                station_id=self.context.station.station_id,
                station_name=self.context.station.station_name,

                operator_id=self.context.operator.id,

                serial_number=self.context.dut.serial,
                model=self.context.dut.model,
                batch=self.context.dut.batch,

                overall_result=("PASS" if self.runtime.overall_result else "FAIL"),

                start_time=self.context.start_time,
                end_time=self.context.end_time,
                execution_time=self.context.execution_time,
                test_results=self.context.results,
            )

            # REPORT GENERATION
            report_manager.generate(report)
            log("INFO",  "Report Generated")


            # FINAL CYCLE TIME UPDATE
            signals.runtime.emit({"slot": self.slot.slot_id, "runtime": self.runtime.execution_time,})
            signals.target_time.emit({"slot": self.slot.slot_id, "target": config_manager.target_cycle_time(),})


            # POST SERVER APIS & OFFLINE MODE CHECK
            if not config_manager.offline_mode():

                status = mes.POST_APIS(self.runtime, report_manager)
                signals.server_upload.emit({"slot": self.slot.slot_id, "status": status,})



            # Todays Data
            signals.todays_data.emit()




    def stop(self):
        self.runtime.stop = True
        self._running = False


    def pause(self):

        if not self._pause_event.is_set():
            return

        logger.info("Execution Paused")

        self._pause_event.clear()


    def resume(self):

        if self._pause_event.is_set():
            return

        logger.info("Execution Resumed")

        self._pause_event.set()


    def wait(self, seconds):

        end = time.time() + seconds

        while time.time() < end:
            self._pause_event.wait()

            if not self._running:
                return False

            time.sleep(0.05)

        return True


    def check_pause(self):

        while not self._pause_event.is_set():
            time.sleep(0.05)
            if not self._running:
                return False

        return True
    

    def run_single(self, testcase_name):

        for step in self.loader.enabled_steps():

            if step.name.lower() == testcase_name.lower():
                self.steps = [step]
                self.execute()
                return

        raise Exception(f"{testcase_name} not found in production.json")
    

    def check_required_instruments(self):

        try:

            # LOADING MES DATA
            mes.server_load()


            instruments = self.context.instruments
            required = set()

            for step in self.steps:

                if step.instrument:
                    for instrument in step.instruments:
                        required.add(instrument)
                    

            required.add("Server")


            # ---------------- DMM ----------------

            if InstrumentType.DMM.value in required:

                if instruments.dmm.connect():
                    system_status_manager.connected(InstrumentType.DMM.value)
                else:
                    system_status_manager.disconnected(InstrumentType.DMM.value)



            # ---------------- PSU ----------------

            if InstrumentType.PSU.value in required:

                if instruments.psu.connect():
                    system_status_manager.connected(InstrumentType.PSU.value)
                else:
                    system_status_manager.disconnected(InstrumentType.PSU.value)



            # ---------------- Relay ----------------

            if InstrumentType.RELAY.value in required:

                if instruments.relay.connect():
                    system_status_manager.connected(InstrumentType.RELAY.value)
                else:
                    system_status_manager.disconnected(InstrumentType.RELAY.value)



            # ---------------- MES ----------------

            if InstrumentType.MES.value in required:

                if mes.connect():
                    system_status_manager.connected(InstrumentType.MES.value)
                else:
                    system_status_manager.disconnected(InstrumentType.MES.value)


        except Exception as res:
            log("ERROR", f"Exception Error [Executor] : {res}")            






