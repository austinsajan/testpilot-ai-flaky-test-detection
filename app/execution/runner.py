"""Re-executes test cases a configurable number of times and records every run."""

from __future__ import annotations

import time
from datetime import datetime
from typing import Callable, Dict, List, Optional

from app.models.test_result import ExecutionHistory, ExecutionStatus, TestExecution

# A test case is any zero-argument callable. It passes if it returns without
# raising (a return value of False also counts as a failure).
TestCase = Callable[[], object]


class RepeatedTestRunner:
    """Runs each test case `repetitions` times and stores each result separately."""

    def __init__(self, repetitions: int = 10, history: Optional[ExecutionHistory] = None) -> None:
        if isinstance(repetitions, bool) or not isinstance(repetitions, int):
            raise TypeError("repetitions must be an integer")
        if repetitions < 1:
            raise ValueError("repetitions must be at least 1")
        self.repetitions = repetitions
        self.history = history if history is not None else ExecutionHistory()

    def run_once(self, test_id: str, test_case: TestCase) -> TestExecution:
        if not callable(test_case):
            raise TypeError(f"Test case {test_id!r} is not callable")
        started_at = datetime.now()
        start = time.perf_counter()
        error: Optional[str] = None
        try:
            result = test_case()
            status = ExecutionStatus.FAIL if result is False else ExecutionStatus.PASS
            if result is False:
                error = "Test returned False"
        except Exception as exc:  # any exception means this run failed
            status = ExecutionStatus.FAIL
            error = f"{type(exc).__name__}: {exc}"
        duration_ms = (time.perf_counter() - start) * 1000
        return self.history.record(
            test_id, status, duration_ms=duration_ms, error_message=error, timestamp=started_at
        )

    def run(self, test_id: str, test_case: TestCase) -> List[TestExecution]:
        return [self.run_once(test_id, test_case) for _ in range(self.repetitions)]

    def run_suite(self, suite: Dict[str, TestCase]) -> ExecutionHistory:
        if not isinstance(suite, dict) or not suite:
            raise ValueError("suite must be a non-empty dict of {test_id: callable}")
        for test_id, test_case in suite.items():
            self.run(test_id, test_case)
        return self.history
