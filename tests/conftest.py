from datetime import datetime, timedelta

import pytest

from app.models.test_result import ExecutionStatus, TestExecution


@pytest.fixture
def make_history():
    """Build a list of executions from a pattern like "PPFP" (P = pass, F = fail)."""

    def _make(pattern: str, test_id: str = "TC-X", errors: str = "AssertionError"):
        start = datetime(2026, 11, 29, 10, 0, 0)
        return [
            TestExecution(
                test_id=test_id,
                status=ExecutionStatus.PASS if ch == "P" else ExecutionStatus.FAIL,
                timestamp=start + timedelta(seconds=i),
                error_message=None if ch == "P" else errors,
            )
            for i, ch in enumerate(pattern)
        ]

    return _make
