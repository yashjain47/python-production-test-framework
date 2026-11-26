# from communication.signals import signals


# class RealtimePanel:

#     def __init__(self, window):

#         self.window = window
#         signals.test_result.connect(self.update_values)


#     def update_values(self, result):

#         # self.window.realtime_value.clear()

#         if result.actual_value is not None:
#             self.window.realtime_value.append(f"Actual : {result.actual_value}")

#         if result.reference_value not in ("", None):
#             self.window.realtime_value.append(f"Reference : {result.reference_value}")

#         for key, value in result.extras.items():
#             self.window.realtime_value.append(f"{key:<18} : {value}")





from communication.signals import signals


class RealtimePanel:
    """Keeps real-time measurements separate for each DUT."""

    def __init__(self, window):
        self.window = window
        self.active_slot = 1
        self.slot_values = {}

        signals.test_result.connect(self.update_values)

    @staticmethod
    def _slot(result):
        if isinstance(result, dict):
            try:
                return int(result.get("slot_id", result.get("slot", 1)))
            except (TypeError, ValueError):
                return 1
        return int(getattr(result, "slot_id", 1))
    

    def set_active_slot(self, slot_id):
        self.active_slot = int(slot_id)
        self._render_slot(self.active_slot)
        

    def update_values(self, result):
        slot_id = self._slot(result)
        
        
        if isinstance(result, dict):
            actual = result.get("actual_value")
            reference = result.get("reference_value")
            extras = result.get("extras") or {}
            test_name = result.get("test_name", "")
            result_status = result.get("test_result", "")
        else:
            actual = getattr(result, "actual_value", None)
            reference = getattr(result, "reference_value", None)
            extras = getattr(result, "extras", {}) or {}
            test_name = getattr(result, "test_name", "")
            result_status = getattr(result, "test_result", "")
             
            
        # print("-------------00000000000000000000000")
        # print(actual)
        # print(reference)
        # print(extras)
        # print(test_name)
        # print(result_status)
        # print("-------------00000000000000000000000")

        lines = self.slot_values.setdefault(slot_id, [])

        if test_name:
            lines.append(f"Test : {test_name}")

        if actual is not None:
            lines.append(f"Actual : {actual}")

        if reference not in ("", None):
            lines.append(f"Reference : {reference}")

        if result_status:
            lines.append(f"Result : {result_status}")

        for key, value in extras.items():
            lines.append(f"{key:<18} : {value}")

        lines.append("-" * 35)

        # Keep the display bounded for long production runs.
        self.slot_values[slot_id] = lines[-500:]

        if slot_id == self.active_slot:
            self._render_slot(slot_id)

    def _render_slot(self, slot_id):
        self.window.realtime_value.clear()
        for line in self.slot_values.get(slot_id, []):
            self.window.realtime_value.append(line)
