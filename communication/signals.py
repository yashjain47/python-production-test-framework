from PyQt5.QtCore import QObject, pyqtSignal


class AppSignals(QObject):
    """
    Central signal manager.
    Every module imports this singleton.
    """

    # ---------- UI Commands ----------
    start_test = pyqtSignal()
    stop_test = pyqtSignal()
    reset_test = pyqtSignal()
    setting_test = pyqtSignal()


    # ---------- Operator ----------
    operator_logged_in = pyqtSignal(dict)


    # ---------- DUT ----------
    dut_scanned = pyqtSignal(str)


    # ---------- Execution ----------
    test_started = pyqtSignal()
    test_finished = pyqtSignal(dict)
    test_aborted = pyqtSignal()


    # ---------- Steps ----------
    current_step = pyqtSignal(str)
    step_finished = pyqtSignal(str, bool)
    current_progress = pyqtSignal(int, int)

    # ---------- Progress ----------
    progress = pyqtSignal(int)


    # ---------- Test Result ----------
    test_result = pyqtSignal(object)


    # ---------- Logs ----------
    log = pyqtSignal(str, str)


    # ---------- Status ----------
    status = pyqtSignal(str)


    # ---------- Errors ----------
    error = pyqtSignal(str)


    # ---------- MES ----------
    mes_upload_started = pyqtSignal()
    mes_upload_success = pyqtSignal()
    mes_upload_failed = pyqtSignal(str)


    # ---------- Testcase List ----------
    test_plan_loaded = pyqtSignal(list)


    # ---------- FINAL STATUS ----------
    final_status = pyqtSignal(str)

 
    # ---------- Run Time ----------
    runtime = pyqtSignal(str)


    # ---------- Target Time ----------
    target_time = pyqtSignal(str)


    # ---------- Server Upload ----------
    server_upload = pyqtSignal(str)


    # ---------- Stop text ----------   
    change_stop_text = pyqtSignal(str)


    # ---------- System Health ----------   
    system_ready = pyqtSignal()
    system_not_ready = pyqtSignal()


    # ---------- Startup Progress ----------   
    startup_progress = pyqtSignal(str)


    # ---------- Step Progress ----------   
    step_finished = pyqtSignal(dict)


    # ---------- System Status Signal ----------   
    system_status_changed = pyqtSignal(dict)


    # ---------- Messagebox Signal ----------
    message_info = pyqtSignal(str, str)      
    message_warning = pyqtSignal(str, str)
    message_error = pyqtSignal(str, str)


    # ---------- Todays Data ----------
    todays_data = pyqtSignal()




signals = AppSignals()