import time
import inspect
import threading
from concurrent.futures import ThreadPoolExecutor, TimeoutError
from typing import Any, Callable, Iterable, Mapping

from backend.models.dut import DUT
from backend.logging.logger import log
from backend.models.station import Station
from backend.execution.test_context import TestContext
from backend.execution.context_models import OperatorContext
from backend.execution.test_result import TestResult, TestStatus


class Executor:
    def __init__(self, dut: DUT, station: Station, *, operator: OperatorContext | None = None, instruments: Any = None, event_callback: Callable[[str, dict[str, Any]], None] | None ):
        
        self.dut = dut
        self.station = station
        self.runtime = dut.runtime

        self.context = TestContext(
            slot_id=dut.slot_id,
            runtime=self.runtime,
            dut=dut,
            station=station,
            operator=operator,
            instruments=instruments,
        )

        self.context.bind_executor(self)

        self.dut.context = self.context
        self.dut.executor = self

        self._event_callback = event_callback

        self._control_condition = threading.Condition()
        self._execution_lock = threading.RLock()

        self._running = False
        self._results: list[TestResult] = []

    @property
    def slot_id(self):
        return self.dut.slot_id

    @property
    def running(self):
        return self._running

    @property
    def results(self):
        return list(self._results)

    def execute_plan(self, steps: Iterable[Any], registry: Mapping[str, Callable[..., Any]] | Any):
        
        with self._execution_lock:
            if self._running:
                raise RuntimeError(
                    f"DUT slot {self.slot_id} is already running."
                )

            self._running = True

        try:
            normalized_steps = list(steps)

            self._prepare_execution()

            enabled_count = sum(
                1
                for step in normalized_steps
                if self._step_enabled(step)
            )

            completed_enabled_steps = 0

            for step_index, step in enumerate(
                normalized_steps,
                start=1,
            ):
                if self._cancel_requested():
                    break

                if not self.check_pause():
                    break

                
                if not self._step_enabled(step):
                    skipped_result = TestResult(
                        test_name=self._step_name(step),
                        test_result=TestStatus.SKIP.value,
                        test_log="Test step is disabled.",
                        slot_id=self.slot_id,
                    ).finish()

                    self._store_result(skipped_result)

                    # Notify the UI/log pipeline of the skipped testcase.
                    self._notify(
                        "step_finished",
                        {
                            "slot_id": self.slot_id,
                            "test_name": skipped_result.test_name,
                            "result": skipped_result.to_dict(),
                        },
                    )

                    continue


                result = self._execute_step(
                    step=step,
                    registry=registry,
                )

                self._store_result(result)
                completed_enabled_steps += 1

                progress = (
                    int(
                        completed_enabled_steps
                        / enabled_count
                        * 100
                    )
                    if enabled_count
                    else 100
                )

                self.dut.progress = max(
                    0,
                    min(100, progress),
                )

                self._notify(
                    "progress",
                    {
                        "slot_id": self.slot_id,
                        "progress": self.dut.progress,
                        "step_index": step_index,
                        "step_name": result.test_name,
                        "result": result.to_dict(),
                    },
                )

                if result.failed:
                    self.runtime.mark_failed(
                        testcase=result.test_name,
                        error=(
                            result.error_message
                            or result.test_log
                        ),
                    )

                    if self._must_stop_after_failure(step):
                        break

            self._finish_execution()
            return list(self._results)

        except Exception as exc:
            self.runtime.mark_failed(
                testcase=self.runtime.current_step,
                error=str(exc),
            )

            self.dut.status = "ERROR"
            self.dut.overall_result = TestStatus.ERROR.value

            self._notify(
                "execution_error",
                {
                    "slot_id": self.slot_id,
                    "error": str(exc),
                },
            )

            raise

        finally:
            self.runtime.finish()
            self._running = False

            self._notify(
                "execution_finished",
                {
                    "slot_id": self.slot_id,
                    "status": self.dut.status,
                    "overall_result": self.dut.overall_result,
                    "progress": self.dut.progress,
                    "execution_time": self.runtime.execution_time,
                },
            )

    def _prepare_execution(self) -> None:
        self._results.clear()
        self.context.results.clear()

        self.runtime.reset()
        self.runtime.start()

        self.dut.results.clear()
        self.dut.fail_testcases.clear()
        self.dut.fail_logs.clear()

        self.dut.status = "RUNNING"
        self.dut.progress = 0
        self.dut.current_step = ""
        self.dut.overall_result = ""

        self._notify(
            "execution_started",
            {
                "slot_id": self.slot_id,
                "serial": self.dut.serial,
            },
        )

    def _finish_execution(self) -> None:
        if self.runtime.abort or self.runtime.stop:
            self.dut.status = "ABORT"
            self.dut.overall_result = TestStatus.ABORT.value
            return

        failing_results = [
            result
            for result in self._results
            if result.failed
        ]

        if failing_results:
            self.dut.status = "FAIL"
            self.dut.overall_result = TestStatus.FAIL.value
        else:
            self.dut.status = "PASS"
            self.dut.overall_result = TestStatus.PASS.value
            self.dut.progress = 100

    def _execute_step(self, step: Any, registry: Mapping[str, Callable[..., Any]] | Any):

        test_name = self._step_name(step)
        function_name = self._step_function_name(step)        
        
        # -----------------------------------------
        # Required instrument availability
        # -----------------------------------------

        required_instruments = self._step_value(step, "requires_instruments", [])

        if isinstance(required_instruments, str):
            required_instruments = [required_instruments]

        missing_instruments = [instrument_name for instrument_name in required_instruments if not self.context.instruments.is_available(instrument_name)]

        if missing_instruments:

            message = ("Skipped because required instrument(s) are unavailable: " + ", ".join(missing_instruments))
            log("WARNING", f"{test_name}: {message}")
            return TestResult(test_name=test_name, test_result=TestStatus.SKIP.value, test_log=message, error_message="", extras={"missing_instruments": missing_instruments}, slot_id=self.slot_id).finish()
            
            
            
        test_callable = self._find_callable(registry=registry, function_name=function_name, test_name=test_name)

        if test_callable is None:
            return TestResult.error_result(
                test_name=test_name,
                error_message=(f"Test function '{function_name}' is not registered."), slot_id=self.slot_id)

        delay_before = self._step_float(
            step,
            "delay_before",
            0.0,
        )

        delay_after = self._step_float(
            step,
            "delay_after",
            0.0,
        )

        retry_count = max(
            0,
            self._step_int(
                step,
                "retry_count",
                self._step_int(step, "retries", 0),
            ),
        )

        retry_delay = max(
            0.0,
            self._step_float(
                step,
                "retry_delay",
                0.0,
            ),
        )

        timeout = max(
            0.0,
            self._step_float(
                step,
                "timeout",
                0.0,
            ),
        )

        parameters = self._step_parameters(step)

        self.runtime.current_step = test_name
        self.dut.current_step = test_name

        self._notify(
            "step_started",
            {
                "slot_id": self.slot_id,
                "test_name": test_name,
            },
        )

        if delay_before and not self.wait(delay_before):
            return self._abort_result(test_name)

        final_result: TestResult | None = None

        for attempt in range(1, retry_count + 2):
            if self._cancel_requested():
                return self._abort_result(
                    test_name=test_name,
                    attempt=attempt,
                )

            if not self.check_pause():
                return self._abort_result(
                    test_name=test_name,
                    attempt=attempt,
                )

            self.runtime.current_retry = attempt - 1

            self._notify(
                "step_attempt",
                {
                    "slot_id": self.slot_id,
                    "test_name": test_name,
                    "attempt": attempt,
                    "maximum_attempts": retry_count + 1,
                },
            )

            try:
                raw_result = self._run_callable(
                    test_callable=test_callable,
                    parameters=parameters,
                    timeout=timeout,
                )

                final_result = TestResult.from_raw(
                    raw_result,
                    test_name=test_name,
                    slot_id=self.slot_id,
                    attempt=attempt,
                )

            except TimeoutError:
                final_result = TestResult(
                    test_name=test_name,
                    test_result=TestStatus.TIMEOUT.value,
                    error_message=(
                        f"Test exceeded timeout of "
                        f"{timeout:g} seconds."
                    ),
                    slot_id=self.slot_id,
                    attempt=attempt,
                ).finish()

            except Exception as exc:
                final_result = TestResult.error_result(
                    test_name=test_name,
                    error_message=str(exc),
                    slot_id=self.slot_id,
                    attempt=attempt,
                )

            self._notify(
                "step_attempt_finished",
                {
                    "slot_id": self.slot_id,
                    "test_name": test_name,
                    "attempt": attempt,
                    "result": final_result.to_dict(),
                },
            )

            if final_result.passed:
                break

            if attempt <= retry_count:
                if retry_delay and not self.wait(retry_delay):
                    return self._abort_result(
                        test_name=test_name,
                        attempt=attempt,
                    )

        if final_result is None:
            final_result = TestResult.error_result(
                test_name=test_name,
                error_message="Test did not produce a result.",
                slot_id=self.slot_id,
            )

        if delay_after and not self.wait(delay_after):
            return self._abort_result(
                test_name=test_name,
                attempt=final_result.attempt,
            )

        self._notify(
            "step_finished",
            {
                "slot_id": self.slot_id,
                "test_name": test_name,
                "result": final_result.to_dict(),
            },
        )

        return final_result

    def _run_callable(
        self,
        test_callable: Callable[..., Any],
        parameters: dict[str, Any],
        timeout: float,
    ) -> Any:
        if timeout <= 0:
            return self._invoke_callable(
                test_callable,
                parameters,
            )

        pool = ThreadPoolExecutor(
            max_workers=1,
            thread_name_prefix=(
                f"dut-{self.slot_id}-test"
            ),
        )

        future = pool.submit(
            self._invoke_callable,
            test_callable,
            parameters,
        )

        try:
            return future.result(timeout=timeout)
        except TimeoutError:
            future.cancel()
            raise
        finally:
            pool.shutdown(
                wait=False,
                cancel_futures=True,
            )

    def _invoke_callable(
        self,
        test_callable: Callable[..., Any],
        parameters: dict[str, Any],
    ) -> Any:
        signature = inspect.signature(test_callable)
        callable_parameters = signature.parameters

        keyword_arguments = dict(parameters)

        for context_name in (
            "context",
            "test_context",
            "ctx",
        ):
            if context_name in callable_parameters:
                keyword_arguments[context_name] = self.context
                return test_callable(**keyword_arguments)

        if "runtime" in callable_parameters:
            keyword_arguments["runtime"] = self.runtime

        if "dut" in callable_parameters:
            keyword_arguments["dut"] = self.dut

        if "station" in callable_parameters:
            keyword_arguments["station"] = self.station

        if any(
            name in callable_parameters
            for name in ("runtime", "dut", "station")
        ):
            return test_callable(**keyword_arguments)

        positional_parameters = [
            parameter
            for parameter in callable_parameters.values()
            if parameter.kind
            in {
                inspect.Parameter.POSITIONAL_ONLY,
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
            }
        ]

        required_positional = [
            parameter
            for parameter in positional_parameters
            if parameter.default is inspect.Parameter.empty
        ]

        accepts_var_keyword = any(
            parameter.kind == inspect.Parameter.VAR_KEYWORD
            for parameter in callable_parameters.values()
        )

        if required_positional:
            return test_callable(
                self.context,
                **keyword_arguments,
            )

        if accepts_var_keyword:
            keyword_arguments.setdefault(
                "context",
                self.context,
            )

        return test_callable(**keyword_arguments)

    def _store_result(
        self,
        result: TestResult,
    ) -> None:
        self._results.append(result)
        self.context.results.append(result)
        self.runtime.results.append(result)
        self.dut.results.append(result)

        if result.failed:
            if result.test_name not in self.dut.fail_testcases:
                self.dut.fail_testcases.append(
                    result.test_name
                )

            if result.error_message:
                self.dut.fail_logs.append(
                    result.error_message
                )

    def pause(self) -> None:
        with self._control_condition:
            if not self._running:
                return

            self.runtime.pause = True
            self.dut.status = "PAUSED"

            self._notify(
                "execution_paused",
                {"slot_id": self.slot_id},
            )

    def resume(self) -> None:
        with self._control_condition:
            self.runtime.pause = False

            if self._running:
                self.dut.status = "RUNNING"

            self._control_condition.notify_all()

            self._notify(
                "execution_resumed",
                {"slot_id": self.slot_id},
            )

    def stop(self) -> None:
        with self._control_condition:
            self.runtime.stop = True
            self.runtime.pause = False

            if self._running:
                self.dut.status = "STOPPING"

            self._control_condition.notify_all()

            self._notify(
                "execution_stop_requested",
                {"slot_id": self.slot_id},
            )

    def abort(self) -> None:
        with self._control_condition:
            self.runtime.abort = True
            self.runtime.stop = True
            self.runtime.pause = False

            if self._running:
                self.dut.status = "ABORT"

            self._control_condition.notify_all()

            self._notify(
                "execution_abort_requested",
                {"slot_id": self.slot_id},
            )

    def check_pause(self) -> bool:
        with self._control_condition:
            while (
                self.runtime.pause
                and not self.runtime.stop
                and not self.runtime.abort
            ):
                self._control_condition.wait(
                    timeout=0.2
                )

            return not self._cancel_requested()

    def wait(self, seconds: float) -> bool:
        duration = max(0.0, float(seconds))
        end_time = time.monotonic() + duration

        while time.monotonic() < end_time:
            if self._cancel_requested():
                return False

            if not self.check_pause():
                return False

            remaining = end_time - time.monotonic()

            time.sleep(
                min(0.05, max(0.0, remaining))
            )

        return not self._cancel_requested()

    def _cancel_requested(self) -> bool:
        return bool(
            self.runtime.stop
            or self.runtime.abort
        )

    def _abort_result(
        self,
        test_name: str,
        attempt: int = 1,
    ) -> TestResult:
        return TestResult(
            test_name=test_name,
            test_result=TestStatus.ABORT.value,
            test_log="Execution was stopped by the operator.",
            slot_id=self.slot_id,
            attempt=attempt,
        ).finish()

    def _must_stop_after_failure(
        self,
        step: Any,
    ) -> bool:
        exit_if_fail = self._step_bool(
            step,
            "exit_if_fail",
            False,
        )

        continue_on_fail = self._step_bool(
            step,
            "continue_on_fail",
            True,
        )

        return exit_if_fail or not continue_on_fail

    @staticmethod
    def _find_callable(
        registry: Mapping[str, Callable[..., Any]] | Any,
        function_name: str,
        test_name: str,
    ) -> Callable[..., Any] | None:
        candidates = [
            function_name,
            test_name,
            function_name.casefold(),
            test_name.casefold(),
        ]

        if isinstance(registry, Mapping):
            for candidate in candidates:
                function = registry.get(candidate)

                if callable(function):
                    return function

            normalized_registry = {
                str(name).casefold(): function
                for name, function in registry.items()
            }

            for candidate in candidates:
                function = normalized_registry.get(
                    candidate.casefold()
                )

                if callable(function):
                    return function

            return None

        for method_name in (
            "get",
            "resolve",
            "get_test",
            "get_function",
        ):
            method = getattr(
                registry,
                method_name,
                None,
            )

            if not callable(method):
                continue

            for candidate in candidates:
                try:
                    function = method(candidate)
                except Exception:
                    continue

                if callable(function):
                    return function

        return None

    @staticmethod
    def _step_value(
        step: Any,
        key: str,
        default: Any = None,
    ) -> Any:
        if isinstance(step, Mapping):
            return step.get(key, default)

        return getattr(step, key, default)

    @classmethod
    def _step_name(cls, step: Any) -> str:
        for key in (
            "name",
            "test_name",
            "step_name",
            "title",
        ):
            value = cls._step_value(
                step,
                key,
                None,
            )

            if value:
                return str(value).strip()

        return "Unnamed Test"

    @classmethod
    def _step_function_name(cls, step: Any) -> str:
        for key in (
            "function",
            "function_name",
            "script",
            "script_name",
            "handler",
        ):
            value = cls._step_value(
                step,
                key,
                None,
            )

            if value:
                return str(value).strip()

        return cls._step_name(step)

    @classmethod
    def _step_enabled(cls, step: Any) -> bool:
        return cls._step_bool(
            step,
            "enabled",
            True,
        )

    @classmethod
    def _step_bool(
        cls,
        step: Any,
        key: str,
        default: bool,
    ) -> bool:
        value = cls._step_value(
            step,
            key,
            default,
        )

        if isinstance(value, bool):
            return value

        if isinstance(value, (int, float)):
            return bool(value)

        return str(value).strip().casefold() in {
            "1",
            "true",
            "yes",
            "on",
            "enabled",
        }

    @classmethod
    def _step_int(
        cls,
        step: Any,
        key: str,
        default: int,
    ) -> int:
        value = cls._step_value(
            step,
            key,
            default,
        )

        try:
            return int(value)
        except (TypeError, ValueError):
            return int(default)

    @classmethod
    def _step_float(
        cls,
        step: Any,
        key: str,
        default: float,
    ) -> float:
        value = cls._step_value(
            step,
            key,
            default,
        )

        try:
            return float(value)
        except (TypeError, ValueError):
            return float(default)

    @classmethod
    def _step_parameters(
        cls,
        step: Any,
    ) -> dict[str, Any]:
        for key in (
            "parameters",
            "params",
            "arguments",
            "kwargs",
        ):
            value = cls._step_value(
                step,
                key,
                None,
            )

            if isinstance(value, Mapping):
                return dict(value)

        return {}

    def _notify(
        self,
        event_name: str,
        payload: dict[str, Any],
    ) -> None:
        if self._event_callback is None:
            return

        try:
            self._event_callback(
                event_name,
                payload,
            )
        except Exception:
            pass
