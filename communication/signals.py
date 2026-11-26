# from PyQt5.QtCore import QObject, pyqtSignal


# class AppSignals(QObject):

#     # ---------------------------------------------------------
#     # Application / UI
#     # ---------------------------------------------------------

#     start_test = pyqtSignal()
#     stop_test = pyqtSignal()
#     reset_test = pyqtSignal()
#     setting_test = pyqtSignal()

#     # ---------------------------------------------------------
#     # Multi DUT control
#     # ---------------------------------------------------------

#     start_slots = pyqtSignal(object)
#     pause_slots = pyqtSignal(object)
#     resume_slots = pyqtSignal(object)
#     stop_slots = pyqtSignal(object)
#     abort_slots = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # Operator
#     # ---------------------------------------------------------

#     operator_logged_in = pyqtSignal(dict)

#     # ---------------------------------------------------------
#     # DUT
#     # ---------------------------------------------------------

#     dut_scanned = pyqtSignal(object)
#     dut_updated = pyqtSignal(object)
#     dut_reset = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # Execution engine
#     # ---------------------------------------------------------

#     engine_started = pyqtSignal(object)
#     engine_finished = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # Test lifecycle
#     # ---------------------------------------------------------

#     test_started = pyqtSignal(object)
#     test_finished = pyqtSignal(object)
#     test_aborted = pyqtSignal(object)
#     execution_paused = pyqtSignal(object)
#     execution_resumed = pyqtSignal(object)
#     execution_stop_requested = pyqtSignal(object)
#     execution_abort_requested = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # Test plan
#     # ---------------------------------------------------------

#     test_plan_loaded = pyqtSignal(list)

#     # ---------------------------------------------------------
#     # Step lifecycle
#     # ---------------------------------------------------------

#     current_step = pyqtSignal(object)
#     step_started = pyqtSignal(object)
#     step_attempt = pyqtSignal(object)
#     step_attempt_finished = pyqtSignal(object)
#     step_finished = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # Progress
#     # ---------------------------------------------------------

#     progress = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # Results
#     # ---------------------------------------------------------

#     test_result = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # Generic logs
#     # ---------------------------------------------------------

#     log = pyqtSignal(str,str,)

#     # ---------------------------------------------------------
#     # Slot-aware logs
#     #
#     # payload:
#     # {
#     #     "slot_id": 1,
#     #     "level": "PASS",
#     #     "message": "Voltage Test PASSED"
#     # }
#     # ---------------------------------------------------------

#     slot_log = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # Status
#     # ---------------------------------------------------------

#     status = pyqtSignal(object)
#     final_status = pyqtSignal(object)
#     error = pyqtSignal(str)

#     # ---------------------------------------------------------
#     # Runtime
#     # ---------------------------------------------------------

#     runtime = pyqtSignal(object)
#     target_time = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # Server / MES
#     # ---------------------------------------------------------

#     mes_upload_started = pyqtSignal(object)
#     mes_upload_success = pyqtSignal(object)
#     mes_upload_failed = pyqtSignal(object)
#     server_upload = pyqtSignal(object)

#     # ---------------------------------------------------------
#     # System
#     # ---------------------------------------------------------

#     system_ready = pyqtSignal()
#     system_not_ready = pyqtSignal()
#     system_status_changed = pyqtSignal(dict)

#     # ---------------------------------------------------------
#     # Startup
#     # ---------------------------------------------------------

#     startup_progress = pyqtSignal(str)

#     # ---------------------------------------------------------
#     # Messages
#     # ---------------------------------------------------------

#     message_info = pyqtSignal(str,str,)
#     message_warning = pyqtSignal(str,str,)
#     message_error = pyqtSignal(str,str,)

#     # ---------------------------------------------------------
#     # Statistics
#     # ---------------------------------------------------------

#     todays_data = pyqtSignal()


# signals = AppSignals()



























from PyQt5.QtCore import QObject, pyqtSignal


class AppSignals(QObject):

    # Application / UI
    start_test = pyqtSignal()
    stop_test = pyqtSignal()
    reset_test = pyqtSignal()
    setting_test = pyqtSignal()

    # Multi-DUT control
    start_slots = pyqtSignal(object)
    pause_slots = pyqtSignal(object)
    resume_slots = pyqtSignal(object)
    stop_slots = pyqtSignal(object)
    abort_slots = pyqtSignal(object)

    # Operator
    operator_logged_in = pyqtSignal(dict)

    # DUT
    dut_scanned = pyqtSignal(object)
    dut_updated = pyqtSignal(object)
    dut_reset = pyqtSignal(object)

    # Execution engine
    engine_started = pyqtSignal(object)
    engine_finished = pyqtSignal(object)
    execution_finished = pyqtSignal(object)

    # Test lifecycle
    test_started = pyqtSignal(object)
    test_finished = pyqtSignal(object)
    test_aborted = pyqtSignal(object)
    execution_paused = pyqtSignal(object)
    execution_resumed = pyqtSignal(object)
    execution_stop_requested = pyqtSignal(object)
    execution_abort_requested = pyqtSignal(object)

    # Test plan
    test_plan_loaded = pyqtSignal(list)

    # Step lifecycle
    current_step = pyqtSignal(object)
    step_started = pyqtSignal(object)
    step_attempt = pyqtSignal(object)
    step_attempt_finished = pyqtSignal(object)
    step_finished = pyqtSignal(object)

    # Progress
    progress = pyqtSignal(object)

    # Legacy single-DUT progress compatibility
    current_progress = pyqtSignal(int, int)

    # Results
    test_result = pyqtSignal(object)

    # Generic logs
    log = pyqtSignal(str, str)

    # Slot-aware logs
    slot_log = pyqtSignal(object)

    # Status
    status = pyqtSignal(object)
    final_status = pyqtSignal(object)
    error = pyqtSignal(str)

    # Runtime
    runtime = pyqtSignal(object)
    target_time = pyqtSignal(object)

    # Stop button
    change_stop_text = pyqtSignal(str)

    # Server / MES
    mes_upload_started = pyqtSignal(object)
    mes_upload_success = pyqtSignal(object)
    mes_upload_failed = pyqtSignal(object)
    server_upload = pyqtSignal(object)

    # System
    system_ready = pyqtSignal()
    system_not_ready = pyqtSignal()
    system_status_changed = pyqtSignal(dict)

    # Startup
    startup_progress = pyqtSignal(str)

    # Messages
    message_info = pyqtSignal(str, str)
    message_warning = pyqtSignal(str, str)
    message_error = pyqtSignal(str, str)

    # Statistics
    todays_data = pyqtSignal()


signals = AppSignals()