from communication.signals import signals


class RealtimePanel:

    def __init__(self, window):

        self.window = window
        signals.test_result.connect(self.update_values)


    def update_values(self, result):

        # self.window.realtime_value.clear()

        if result.actual_value is not None:
            self.window.realtime_value.append(f"Actual : {result.actual_value}")

        if result.reference_value not in ("", None):
            self.window.realtime_value.append(f"Reference : {result.reference_value}")

        for key, value in result.extras.items():
            self.window.realtime_value.append(f"{key:<18} : {value}")




            