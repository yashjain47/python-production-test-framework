from backend.execution.test_context import test_context


class ValidationManager:
    """
   Validates a testcase before execution.
    """

    @staticmethod
    def validate(step):

        # ---------------------------------
        # MAC Address Required
        # ---------------------------------
        if step.mac_required:

            mac = getattr(test_context.dut, "mac", "")
            if not mac:
                return False, "MAC Address Required"

        # ---------------------------------
        # DUT Serial Required
        # ---------------------------------
        if not test_context.dut.serial:
            return False, "DUT NOT SCANNED"

        # ---------------------------------
        # Operator Required
        # ---------------------------------
        if not test_context.operator.id:
            return False, "Operator Not Logged In"

        return True, ""