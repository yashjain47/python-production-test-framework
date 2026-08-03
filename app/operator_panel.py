from PyQt5.QtWidgets import QInputDialog

from backend.logging.logger import *
from backend.execution.state_machine import state_machine, AppState
from backend.execution.test_context import test_context




# ID card / operator auth
class OperatorManager:

    def __init__(self, window):
        self.window = window

    def scan(self):
        try:

            operator_data, ok = QInputDialog.getText(self.window, "Operator Panel", "Please Scan the Employee/Operator ID Card.")
            log("INFO",  f"Operator Details : {operator_data}")

            if not operator_data or not ok:
                log("ERROR", f"Unable to Scan the Operator ID. {operator_data}")
                return
        
            if "VVDN" in operator_data.upper():
                operator_name = (str(operator_data).upper()).split("VVDN")[0]
                operator_id = (str(operator_data).upper()).split("VVDN")[-1]

                self.window.lbl_op_id.setText(f"VVDN{operator_id}")
                self.window.lbl_op_name.setText(operator_name)

                self.window.lbl_op_id.setEnabled(False)
                self.window.lbl_op_name.setEnabled(False)
                self.window.btn_scan.setEnabled(False)

                state_machine.change_state(AppState.OPERATOR_READY)

                test_context.operator.id = f"VVDN{operator_id}"
                test_context.operator.name = operator_name

            else:
                log("ERROR", f"Unable to Fetch the Operator Details. {operator_data}")

        except Exception as Error:
            log("ERROR", "Unable to Scan the Operator ID.")
            log("ERROR", f"Error : {Error}")

        

