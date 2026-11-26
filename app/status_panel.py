# from datetime import date
# from backend.logging.logger import *
# from instruments.common.utils import ping_server
# from communication.signals import signals
# from backend.config.config_manager import config_manager



# class StatusPanel:
#     ''' Updating Final Status to UI '''

#     def __init__(self, window, ALL_PATH):
#         self.window = window
#         self.ALL_PATH = ALL_PATH
        
#         # LIVE EXECUTION SIGNALS
#         signals.status.connect(self.update_status)
#         signals.current_step.connect(self.update_current_step)
#         signals.progress.connect(self.update_progress)

        
#         # FINAL FOOTER SIGNALS
#         signals.final_status.connect(self.update_final_result)
#         signals.server_upload.connect(self.update_server_status)
#         signals.current_progress.connect(self.update_current_progress)
#         signals.runtime.connect(self.window.lbl_runtime.setText)
#         signals.target_time.connect(self.window.lbl_cycletime.setText)
#         signals.todays_data.connect(self.todays_data)


#         # CHANGE STOP TEXT 
#         signals.change_stop_text.connect(self.window.btn_stop.setText)
#         self.update_final_result("IDLE")


#         self.colors = {
#             "IDLE": "#808080",
#             "WAITING": "#808080",

#             "RUNNING": "#1E88E5",
#             "DUT_READY": "#1565C0",
#             "RETRYING": "#1E88E5",
            
#             "PASS": "#2E7D32",
#             "SUCCESS": "#2E7D32",
            
#             "FAIL": "#C62828",
#             "FAILED": "#C62828",

#             "ERROR": "#C62828",
#             "STOPPING": "#F9A825",

#             "UPLOADING": "#F45F20",
#         }
  

#     def run(self, testresult_list:list):

#         try:

#             # Loading Station JSon File
#             station_data = config_manager.station()


#             # Predefined
#             status_color = """font: bold 10pt "Segoe UI";""" 


#             # Checking Server Connectivity
#             server_status = ping_server()
#             if  "DISCONNECTED" not in server_status:

#                 server_status = station_data['UPLOAD_STARTED']    
#                 self.window.lbl_final_server_status.setText(server_status)    
                
#                 server_status = station_data['UPLOAD_RUNNING']
#                 self.window.lbl_final_server_status.setText(server_status)    
                
#                 # Call the POST APIs
#                 'Called Api'

#                 if self.post_api_status == "PASS":
#                     server_status = station_data['UPLOAD_COMPLETED']
#                     self.window.lbl_final_server_status.setText(server_status) 

#             else:
#                 server_status = station_data['DISCONNECTED']
#                 self.window.lbl_final_server_status.setText(server_status)  


#             # Finalising Final Status
#             if len(testresult_list) == 0:
#                 self.final_status = ""

#             else:

#                 for i in testresult_list:
#                     if "FAIL" in str(i).upper():
#                         self.final_status = "FAIL"
#                         status_color = """color: red; font: bold 10pt "Segoe UI";""" 
#                         break

#                     else:
#                         if server_status == station_data['UPLOAD_COMPLETED']:                        
#                             status_color = """color: green; font: bold 10pt "Segoe UI";"""  
#                             self.final_status = "PASS"


#             log("INFO",  f"FINAL STATUS : {self.final_status}")

#             self.window.lbl_final_status.setText(self.final_status)
#             self.window.lbl_final_status.setStyleSheet(status_color)
#             self.window.lbl_final_server_status.setText(server_status)

#             section("COMPLETED")

#         except Exception as Error:
#             log("ERROR", f"Unable to Append the Log in Log viewer")
#             log("ERROR", f"Error : {Error}")


#     def update_status(self, state):

#         self.window.lbl_status.setText(state)

#         # ---------- Default ----------
#         self.window.btn_start.setEnabled(False)
#         self.window.btn_stop.setEnabled(False)
#         self.window.btn_retest.setEnabled(False)

#         # If your UI has a Setting button
#         if hasattr(self.window, "btn_setting"):
#             self.window.btn_setting.setEnabled(False)


#         # ---------- DUT Ready ----------
#         if state == "DUT_READY":

#             self.window.btn_start.setEnabled(True)
#             self.window.btn_retest.setEnabled(True)

#             if hasattr(self.window, "btn_setting"):
#                 self.window.btn_setting.setEnabled(True)

        
#         # ---------- Running ----------
#         elif state == "RUNNING":

#             self.window.btn_stop.setEnabled(True)

#             if hasattr(self.window, "_paused") and self.window._paused:
#                 self.window.btn_stop.setText("Resume")
#             else:
#                 self.window.btn_stop.setText("Stop")

        
#         # ---------- Paused / Stopped ----------
#         elif state in ("PAUSED", "STOPPED"):

#             self.window.btn_stop.setEnabled(True)
#             self.window.btn_stop.setText("Resume")
        
        
#         # ---------- Finished ----------
#         elif state == "FINISHED":

#             self.window.btn_start.setEnabled(True)
#             self.window.btn_retest.setEnabled(True)

#             self.window.btn_stop.setEnabled(False)
#             self.window.btn_stop.setText("Stop")

#             if hasattr(self.window, "btn_setting"):
#                 self.window.btn_setting.setEnabled(True)


#         # ---------- Error ----------
#         elif state == "ERROR":

#             self.window.btn_start.setEnabled(True)
#             self.window.btn_retest.setEnabled(True)

#             self.window.btn_stop.setEnabled(False)
#             self.window.btn_stop.setText("Stop")

#             if hasattr(self.window, "btn_setting"):
#                 self.window.btn_setting.setEnabled(True)


#         # ---------- Idle ----------
#         elif state == "IDLE":

#             if hasattr(self.window, "btn_setting"):
#                 self.window.btn_setting.setEnabled(True)



#         # ---------- OPERATOR READY ----------
#         elif state == "OPERATOR_READY":

#             self.window.btn_start.setEnabled(True)
#             self.window.btn_retest.setEnabled(True)

#             if hasattr(self.window, "btn_setting"):
#                 self.window.btn_setting.setEnabled(True)


#     def update_current_step(self, step):
#         self.window.lbl_current_step.setText(step)


#     def update_progress(self, value):
#         self.window.progressbar.setValue(value)


#     def update_current_progress(self, current, total):
#         self.window.lbl_progress.setText(f"{current}/{total}")


#     def update_final_result(self, result):

#         # self.window.lbl_final_status.setText(stresultate)

#         # self.window.lbl_final_status.setStyleSheet(
#         #     f"""
#         #     QLabel {{
#         #         color:{self.colors.get(result, "black")};
#         #         font: bold 10pt "Segoe UI";
#         #     }}
#         #     """
#         # )

#         label = self.window.lbl_final_status
#         label.setText(result)

#         if result == "PASS":

#             label.setStyleSheet("""
#                 QLabel{
#                     background:#16a34a;
#                     color:white;
#                     font:900 18pt;
#                     border-radius:8px;
#                     padding:8px;
#                 }
#             """)

#         elif result == "FAIL":

#             label.setStyleSheet("""
#                 QLabel{
#                     background:#dc2626;
#                     color:white;
#                     font:900 18pt;
#                     border-radius:8px;
#                     padding:8px;
#                 }
#             """)

#         else:

#             label.setStyleSheet("""
#                 QLabel{
#                     background:#64748b;
#                     color:white;
#                     font:900 18pt;
#                     border-radius:8px;
#                     padding:8px;
#                 }
#             """)



#         self.window.btn_start.setEnabled(True)
#         self.window.btn_stop.setEnabled(True)
#         self.window.btn_retest.setEnabled(True)


#     def update_server_status(self, status):

#         self.window.lbl_final_server_status.setText(status)

#         self.window.lbl_final_server_status.setStyleSheet(
#             f"""
#             QLabel{{
#                 color:{self.colors.get(status, "black")};
#                 font: bold 10pt;
#             }}
#             """
#         )



#     def todays_data(self):

#         today = date.today().isoformat()
#         # print("Todays date : ",today)
#         station_data = config_manager.station()
#         # print("station-date",station_data)

#         if station_data["statistics_date"] != today:
#             print("Not Matched.")

#             data = {"statistics_date" : today, "pass" : 0, "fail" : 0, "total" : 0, "yield" : 0.00} 
#             config_manager.save("station", data)


#         pass_ = str(station_data['pass'])
#         fail_ = str(station_data['fail'])
#         total_ = str(station_data['total'])
#         yield_ = str(station_data['yield'])

#         self.window.lbl_pass.setText(pass_)
#         self.window.lbl_fail.setText(fail_)
#         self.window.lbl_total.setText(total_)
#         self.window.lbl_yield.setText(f"{yield_}")

#         self.window.lbl_pass.setStyleSheet(
#             f"""
#             QLabel{{
#                 color:{self.colors.get("PASS", "black")};
#                 font: bold 10pt;
#             }}
#             """
#         )

#         self.window.lbl_fail.setStyleSheet(
#             f"""
#             QLabel{{
#                 color:{self.colors.get("FAIL", "black")};
#                 font: bold 10pt;
#             }}
#             """
#         )


#         self.window.lbl_yield.setStyleSheet(
#             f"""
#             QLabel{{
#                 color:{self.colors.get("IDLE", "black")};
#                 font: bold 10pt;
#             }}
#             """
#         )

#         self.window.lbl_total.setStyleSheet(
#             f"""
#             QLabel{{
#                 color:{self.colors.get("IDLE", "black")};
#                 font: bold 10pt;
#             }}
#             """
#         )


















from datetime import date

from backend.logging.logger import log, section
from instruments.common.utils import ping_server
from communication.signals import signals
from backend.config.config_manager import config_manager


class StatusPanel:
    """Displays station-wide statistics and selected-DUT execution state."""

    def __init__(self, window, ALL_PATH):
        self.window = window
        self.ALL_PATH = ALL_PATH
        self.active_slot = 1
        self.slot_states = {}

        self.colors = {
            "IDLE": "#808080",
            "WAITING": "#808080",
            "READY": "#1565C0",
            "DUT_READY": "#1565C0",
            "OPERATOR_READY": "#1565C0",
            "RUNNING": "#1E88E5",
            "RETRYING": "#1E88E5",
            "PAUSED": "#F9A825",
            "STOPPING": "#F9A825",
            "PASS": "#2E7D32",
            "SUCCESS": "#2E7D32",
            "FINISHED": "#2E7D32",
            "FAIL": "#C62828",
            "FAILED": "#C62828",
            "ERROR": "#C62828",
            "ABORT": "#C62828",
            "UPLOADING": "#F45F20",
        }

        signals.status.connect(self.update_status)
        signals.current_step.connect(self.update_current_step)
        signals.progress.connect(self.update_progress)
        signals.final_status.connect(self.update_final_result)
        signals.server_upload.connect(self.update_server_status)
        signals.current_progress.connect(self.update_current_progress)
        signals.runtime.connect(self.update_runtime)
        signals.target_time.connect(self.window.lbl_cycletime.setText)
        signals.todays_data.connect(self.todays_data)
        signals.change_stop_text.connect(self.window.btn_stop.setText)

        self._set_result_style("")

    def set_active_slot(self, slot_id):
        self.active_slot = int(slot_id)
        state = self.slot_states.get(self.active_slot, {})
        self._render_state(state)

    @staticmethod
    def _slot(payload):
        if not isinstance(payload, dict):
            return None
        value = payload.get("slot_id", payload.get("slot"))
        try:
            return int(value) if value is not None else None
        except (TypeError, ValueError):
            return None

    def _store(self, slot_id, key, value):
        if slot_id is None:
            return
        self.slot_states.setdefault(slot_id, {})[key] = value
        if slot_id == self.active_slot:
            self._render_state(self.slot_states[slot_id])

    def _render_state(self, state):
        status = state.get("status", "IDLE")
        self.window.lbl_status.setText(status)

        self.window.lbl_current_step.setText(
            state.get("current_step", "-") or "-"
        )

        progress = state.get("progress", 0)
        try:
            progress = max(0, min(100, int(progress)))
        except (TypeError, ValueError):
            progress = 0

        self.window.progressbar.setValue(progress)
        self.window.lbl_progress.setText(f"{progress}%")

        result = state.get("result", "")
        self.window.lbl_final_status.setText(result)
        self._set_result_style(result)

        self.window.lbl_runtime.setText(
            str(state.get("runtime", "") or "")
        )

        self.window.lbl_final_server_status.setText(
            str(state.get("server_status", "") or "")
        )

        self._set_controls(status)

    def _set_controls(self, status):
        busy = status in ("RUNNING", "PAUSED", "STOPPING")
        ready = status in (
            "DUT_READY", "OPERATOR_READY", "READY",
            "FINISHED", "PASS", "FAIL", "ERROR", "IDLE"
        )

        self.window.btn_start.setEnabled(ready and not busy)
        self.window.btn_stop.setEnabled(busy)
        self.window.btn_retest.setEnabled(ready and not busy)

        if hasattr(self.window, "btn_setting"):
            self.window.btn_setting.setEnabled(not busy)

        self.window.btn_stop.setText(
            "Resume" if status == "PAUSED" else "Stop"
        )

    def update_status(self, payload):
        # Legacy global state-machine event: safe only for one DUT.
        if isinstance(payload, str):
            if getattr(self.window.station_manager, "dut_count", 1) == 1:
                self._store(1, "status", payload)
            return

        slot_id = self._slot(payload)
        if slot_id is None:
            return

        self._store(slot_id, "status", str(payload.get("status", "IDLE")))

    def update_current_step(self, payload):
        if isinstance(payload, str):
            if getattr(self.window.station_manager, "dut_count", 1) == 1:
                self._store(1, "current_step", payload)
            return

        slot_id = self._slot(payload)
        if slot_id is None:
            return

        name = payload.get(
            "test_name",
            payload.get("step_name", payload.get("name", "-"))
        )
        self._store(slot_id, "current_step", str(name or "-"))

    def update_progress(self, payload):
        if isinstance(payload, (int, float)):
            if getattr(self.window.station_manager, "dut_count", 1) == 1:
                self._store(1, "progress", payload)
            return

        slot_id = self._slot(payload)
        if slot_id is None:
            return

        self._store(slot_id, "progress", payload.get("progress", 0))

    def update_current_progress(self, current, total):
        if getattr(self.window.station_manager, "dut_count", 1) != 1:
            return
        self.window.lbl_progress.setText(f"{current}/{total}")

    def update_final_result(self, payload):
        if isinstance(payload, str):
            if getattr(self.window.station_manager, "dut_count", 1) == 1:
                self._store(1, "result", payload)
                self._store(1, "status", payload)
            return

        slot_id = self._slot(payload)
        if slot_id is None:
            return

        result = str(
            payload.get("status", payload.get("overall_result", ""))
        ).upper()

        self._store(slot_id, "result", result)
        self._store(slot_id, "status", result)

    def update_runtime(self, payload):
        if isinstance(payload, str):
            if getattr(self.window.station_manager, "dut_count", 1) == 1:
                self._store(1, "runtime", payload)
            return

        slot_id = self._slot(payload)
        if slot_id is None:
            return

        self._store(slot_id, "runtime", payload.get("runtime", ""))

    def update_server_status(self, payload):
        if isinstance(payload, dict):
            slot_id = self._slot(payload)
            if slot_id is not None:
                self._store(
                    slot_id,
                    "server_status",
                    payload.get("status", ""),
                )
            return

        # Station-wide server status.
        self.window.lbl_final_server_status.setText(str(payload))

    def _set_result_style(self, result):
        color = self.colors.get(str(result).upper(), "#64748b")
        self.window.lbl_final_status.setStyleSheet(
            f"""
            QLabel {{
                background: {color};
                color: white;
                font: 900 10pt;
                border-radius: 2px;
                padding: 2px;
            }}
            """
        )

    def todays_data(self):
        today = date.today().isoformat()
        station_data = config_manager.station()

        if station_data.get("statistics_date") != today:
            data = {
                "statistics_date": today,
                "pass": 0,
                "fail": 0,
                "total": 0,
                "yield": 0.0,
            }
            config_manager.save("station", data)
            station_data = config_manager.station()

        self.window.lbl_pass.setText(str(station_data.get("pass", 0)))
        self.window.lbl_fail.setText(str(station_data.get("fail", 0)))
        self.window.lbl_total.setText(str(station_data.get("total", 0)))
        self.window.lbl_yield.setText(str(station_data.get("yield", 0.0)))

        self.window.lbl_pass.setStyleSheet(
            f"color:{self.colors['PASS']}; font-weight:bold;"
        )
        self.window.lbl_fail.setStyleSheet(
            f"color:{self.colors['FAIL']}; font-weight:bold;"
        )
