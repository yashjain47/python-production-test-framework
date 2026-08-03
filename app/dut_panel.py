from backend.logging.logger import *
from backend.execution.state_machine import state_machine, AppState
from backend.execution.test_context import test_context
from backend.logging.logger import set_serial_number



class DUTManager:

    def __init__(self, window):
        self.window = window
        

    def dut_check(self):
        try:

            # Checking Operator Field
            if len(self.window.lbl_op_id.text()) != 0:            


                # Checking Serial Number
                serialnumber = self.window.txt_serial_number.text()
                if not serialnumber:
                    log("ERROR", f"INVALID SERIAL NUMBER. {serialnumber}")
                    return False
                

                # UPDATING LOG FILE NAME FROM TEMP TO SERIAL NUMBER
                set_serial_number(serialnumber)
                log("INFO",  f"Serial Number : {serialnumber}")

                
                self.window.txt_model.setEnabled(False)
                self.window.txt_batch.setEnabled(False)  
                self.window.txt_serial_number.setEnabled(False)

                test_context.dut.serial = self.window.txt_serial_number.text().strip()
                test_context.dut.model = self.window.txt_model.text().strip()
                test_context.dut.batch = self.window.txt_batch.text().strip()

                state_machine.change_state(AppState.DUT_READY)
                return True

            else:
                log("ERROR", "Please Fill the Operator Details Correct!")
                return False


        except Exception as Error:
            log("ERROR", f"INVALID SERIAL NUMBER. {serialnumber}")
            log("ERROR", f"Error : {Error}")

            return False



