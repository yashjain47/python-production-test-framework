from datetime import date
from backend.logging.logger import *
from instruments.common.utils import ping_server
from communication.signals import signals
from backend.config.config_manager import config_manager



class StatusPanel:
    ''' Updating Final Status to UI '''

    def __init__(self, window, ALL_PATH):
        self.window = window
        self.ALL_PATH = ALL_PATH
        
        # LIVE EXECUTION SIGNALS
        signals.status.connect(self.update_status)
        signals.current_step.connect(self.update_current_step)
        signals.progress.connect(self.update_progress)

        
        # FINAL FOOTER SIGNALS
        signals.final_status.connect(self.update_final_result)
        signals.server_upload.connect(self.update_server_status)
        signals.current_progress.connect(self.update_current_progress)
        signals.runtime.connect(self.window.lbl_runtime.setText)
        signals.target_time.connect(self.window.lbl_cycletime.setText)
        signals.todays_data.connect(self.todays_data)


        # CHANGE STOP TEXT 
        signals.change_stop_text.connect(self.window.btn_stop.setText)
        self.update_final_result("IDLE")


        self.colors = {
            "IDLE": "#808080",
            "WAITING": "#808080",

            "RUNNING": "#1E88E5",
            "DUT_READY": "#1565C0",
            "RETRYING": "#1E88E5",
            
            "PASS": "#2E7D32",
            "SUCCESS": "#2E7D32",
            
            "FAIL": "#C62828",
            "FAILED": "#C62828",

            "ERROR": "#C62828",
            "STOPPING": "#F9A825",

            "UPLOADING": "#F45F20",
        }
  

    def run(self, testresult_list:list):

        try:

            # Loading Station JSon File
            station_data = config_manager.station()


            # Predefined
            status_color = """font: bold 10pt "Segoe UI";""" 


            # Checking Server Connectivity
            server_status = ping_server()
            if  "DISCONNECTED" not in server_status:

                server_status = station_data['UPLOAD_STARTED']    
                self.window.lbl_final_server_status.setText(server_status)    
                
                server_status = station_data['UPLOAD_RUNNING']
                self.window.lbl_final_server_status.setText(server_status)    
                
                # Call the POST APIs
                'Called Api'

                if self.post_api_status == "PASS":
                    server_status = station_data['UPLOAD_COMPLETED']
                    self.window.lbl_final_server_status.setText(server_status) 

            else:
                server_status = station_data['DISCONNECTED']
                self.window.lbl_final_server_status.setText(server_status)  


            # Finalising Final Status
            if len(testresult_list) == 0:
                self.final_status = ""

            else:

                for i in testresult_list:
                    if "FAIL" in str(i).upper():
                        self.final_status = "FAIL"
                        status_color = """color: red; font: bold 10pt "Segoe UI";""" 
                        break

                    else:
                        if server_status == station_data['UPLOAD_COMPLETED']:                        
                            status_color = """color: green; font: bold 10pt "Segoe UI";"""  
                            self.final_status = "PASS"


            log("INFO",  f"FINAL STATUS : {self.final_status}")

            self.window.lbl_final_status.setText(self.final_status)
            self.window.lbl_final_status.setStyleSheet(status_color)
            self.window.lbl_final_server_status.setText(server_status)

            section("COMPLETED")

        except Exception as Error:
            log("ERROR", f"Unable to Append the Log in Log viewer")
            log("ERROR", f"Error : {Error}")


    def update_status(self, state):

        self.window.lbl_status.setText(state)

        # ---------- Default ----------
        self.window.btn_start.setEnabled(False)
        self.window.btn_stop.setEnabled(False)
        self.window.btn_retest.setEnabled(False)

        # If your UI has a Setting button
        if hasattr(self.window, "btn_setting"):
            self.window.btn_setting.setEnabled(False)


        # ---------- DUT Ready ----------
        if state == "DUT_READY":

            self.window.btn_start.setEnabled(True)
            self.window.btn_retest.setEnabled(True)

            if hasattr(self.window, "btn_setting"):
                self.window.btn_setting.setEnabled(True)

        
        # ---------- Running ----------
        elif state == "RUNNING":

            self.window.btn_stop.setEnabled(True)

            if hasattr(self.window, "_paused") and self.window._paused:
                self.window.btn_stop.setText("Resume")
            else:
                self.window.btn_stop.setText("Stop")

        
        # ---------- Paused / Stopped ----------
        elif state in ("PAUSED", "STOPPED"):

            self.window.btn_stop.setEnabled(True)
            self.window.btn_stop.setText("Resume")
        
        
        # ---------- Finished ----------
        elif state == "FINISHED":

            self.window.btn_start.setEnabled(True)
            self.window.btn_retest.setEnabled(True)

            self.window.btn_stop.setEnabled(False)
            self.window.btn_stop.setText("Stop")

            if hasattr(self.window, "btn_setting"):
                self.window.btn_setting.setEnabled(True)


        # ---------- Error ----------
        elif state == "ERROR":

            self.window.btn_start.setEnabled(True)
            self.window.btn_retest.setEnabled(True)

            self.window.btn_stop.setEnabled(False)
            self.window.btn_stop.setText("Stop")

            if hasattr(self.window, "btn_setting"):
                self.window.btn_setting.setEnabled(True)


        # ---------- Idle ----------
        elif state == "IDLE":

            if hasattr(self.window, "btn_setting"):
                self.window.btn_setting.setEnabled(True)



        # ---------- OPERATOR READY ----------
        elif state == "OPERATOR_READY":

            self.window.btn_start.setEnabled(True)
            self.window.btn_retest.setEnabled(True)

            if hasattr(self.window, "btn_setting"):
                self.window.btn_setting.setEnabled(True)


    def update_current_step(self, step):
        self.window.lbl_current_step.setText(step)


    def update_progress(self, value):
        self.window.progressbar.setValue(value)


    def update_current_progress(self, current, total):
        self.window.lbl_progress.setText(f"{current}/{total}")


    def update_final_result(self, result):

        # self.window.lbl_final_status.setText(stresultate)

        # self.window.lbl_final_status.setStyleSheet(
        #     f"""
        #     QLabel {{
        #         color:{self.colors.get(result, "black")};
        #         font: bold 10pt "Segoe UI";
        #     }}
        #     """
        # )

        label = self.window.lbl_final_status
        label.setText(result)

        if result == "PASS":

            label.setStyleSheet("""
                QLabel{
                    background:#16a34a;
                    color:white;
                    font:900 18pt;
                    border-radius:8px;
                    padding:8px;
                }
            """)

        elif result == "FAIL":

            label.setStyleSheet("""
                QLabel{
                    background:#dc2626;
                    color:white;
                    font:900 18pt;
                    border-radius:8px;
                    padding:8px;
                }
            """)

        else:

            label.setStyleSheet("""
                QLabel{
                    background:#64748b;
                    color:white;
                    font:900 18pt;
                    border-radius:8px;
                    padding:8px;
                }
            """)



        self.window.btn_start.setEnabled(True)
        self.window.btn_stop.setEnabled(True)
        self.window.btn_retest.setEnabled(True)


    def update_server_status(self, status):

        self.window.lbl_final_server_status.setText(status)

        self.window.lbl_final_server_status.setStyleSheet(
            f"""
            QLabel{{
                color:{self.colors.get(status, "black")};
                font: bold 10pt;
            }}
            """
        )



    def todays_data(self):

        today = date.today().isoformat()
        # print("Todays date : ",today)
        station_data = config_manager.station()
        # print("station-date",station_data)

        if station_data["statistics_date"] != today:
            print("Not Matched.")

            data = {"statistics_date" : today, "pass" : 0, "fail" : 0, "total" : 0, "yield" : 0.00} 
            config_manager.save("station", data)


        pass_ = str(station_data['pass'])
        fail_ = str(station_data['fail'])
        total_ = str(station_data['total'])
        yield_ = str(station_data['yield'])

        self.window.lbl_pass.setText(pass_)
        self.window.lbl_fail.setText(fail_)
        self.window.lbl_total.setText(total_)
        self.window.lbl_yield.setText(f"{yield_}")

        self.window.lbl_pass.setStyleSheet(
            f"""
            QLabel{{
                color:{self.colors.get("PASS", "black")};
                font: bold 10pt;
            }}
            """
        )

        self.window.lbl_fail.setStyleSheet(
            f"""
            QLabel{{
                color:{self.colors.get("FAIL", "black")};
                font: bold 10pt;
            }}
            """
        )


        self.window.lbl_yield.setStyleSheet(
            f"""
            QLabel{{
                color:{self.colors.get("IDLE", "black")};
                font: bold 10pt;
            }}
            """
        )

        self.window.lbl_total.setStyleSheet(
            f"""
            QLabel{{
                color:{self.colors.get("IDLE", "black")};
                font: bold 10pt;
            }}
            """
        )



