from PyQt5.QtWidgets import QMessageBox
from communication.signals import signals

from app.dut_panel import DUTManager
from app.test_list import TestCaseList
from app.messagebox import MessageBox

from backend.logging.logger import *
from backend.execution.test_context import test_context
from backend.config.config_manager import config_manager
from backend.execution.state_machine import state_machine, AppState


class ControlPanel:
    """ 
    Control panel
    Handling Start , Stop , Retest and Setting Button
    """


    def __init__(self, window, ALL_PATH):
        self.window = window
        self.ALL_PATH = ALL_PATH
        self.test_case_list = TestCaseList(self.window, self.ALL_PATH)
        self.dutmanager = DUTManager(self.window)


    def _is_system_ready(self, allow_not_ready=False):
        ''' Helper method to validate system and server states '''

        system_status = self.window.btn_system.text() 
        
        # Clearing Testcase list and values widget 
        self.window.realtime_value.clear()
        self.window.testcase_list.clear()

        station_data = config_manager.helpers()

        # Validate system status
        if (not allow_not_ready and station_data['NOT_READY'] in system_status) or station_data['CONFIGURING'] in system_status: 
            self._handle_error("System is not Ready!!!")
            return False 
                
        
        # Checking DUT Details
        if not self.dutmanager.dut_check():
            return False

        return True


    def _handle_error(self, message):
        ''' Helper to log and display errors '''
        log("ERROR", message) 


    def start(self): 
        ''' Start Button [ Starting the Testing ] ''' 

        try:

            if not self._is_system_ready():
                return 
            
            if (state_machine.current_state != AppState.DUT_READY):
                return
            

            # if len(self.window.lbl_final_status.text()) != 0:
            #     log("INFO",  "Clearing...")
            #     self.retest()
            #     return


            signals.start_test.emit()

            # DISABLE THE START BUTTON
            self.window.btn_start.setEnabled(False)

        except Exception as Error: 
            self._handle_error(f"Error : {Error}") 


    def stop(self):

        try:

            if state_machine.current_state == AppState.RUNNING:

                reply = MessageBox.question(self.window, "Pause Test", "Do you want to pause the current test?")
                if reply != QMessageBox.Yes:
                    return

                signals.stop_test.emit()
                self.window.btn_stop.setText("Resume")
                return

            if state_machine.current_state == AppState.PAUSED:
                signals.stop_test.emit()
                self.window.btn_stop.setText("Stop")

        except Exception as Error: 
            self._handle_error(f"Error : {Error}")


    def retest(self):
        ''' Retest Button [ Retesting ] ''' 

        try:

            if state_machine.is_running():

                MessageBox.warning( self.window, "Retest", "Unable to retest.\n\nA test execution is currently running." )
                return

            reply = MessageBox.question(self.window, "Retest", "Do you want to clear the current test and start a new one?")
            if reply != QMessageBox.Yes:
                return

            test_context.reset()
            signals.reset_test.emit()

            state_machine.change_state(AppState.DUT_READY)
            self.window.btn_start.setEnabled(True)
            

        except Exception as Error: 
            self._handle_error(f"Error : {Error}")

