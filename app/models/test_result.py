"""Data model for recording individual test executions and their history."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, Iterable, List, Optional


class ExecutionStatus(str, Enum):
    """Outcome of a single test execution."""

    PASS = "PASS"
    FAIL = "FAIL"

    @classmethod
    def parse(cls, value: "ExecutionStatus | str") -> "ExecutionStatus":
        """Accept an ExecutionStatus or a case-insensitive 'pass'/'fail' string."""
        if isinstance(value, ExecutionStatus):
            return value
        if isinstance(value, str):
            try:
                return cls(value.strip().upper())
            except ValueError:
                pass
        raise ValueError(f"Invalid execution status: {value!r} (expected PASS or FAIL)")


@dataclass(frozen=True)
class TestExecution:
    """One run of one test case."""

    test_id: str
    status: ExecutionStatus
    timestamp: datetime = field(default_factory=datetime.now)
    duration_ms: float = 0.0
    error_message: Optional[str] = None

    # Tell pytest this is not a test class despite the "Test" prefix.
    __test__ = False

    def __post_init__(self) -> None:
        if not isinstance(self.test_id, str) or not self.test_id.strip():
            raise ValueError("test_id must be a non-empty string")
        object.__setattr__(self, "status", ExecutionStatus.parse(self.status))
        if not isinstance(self.timestamp, datetime):
            raise TypeError("timestamp must be a datetime")
        if self.duration_ms < 0:
            raise ValueError("duration_ms cannot be negative")

    @property
    def passed(self) -> bool:
        return self.status is ExecutionStatus.PASS


class ExecutionHistory:
    """Keeps every recorded execution, in the order it was recorded."""

    def __init__(self, executions: Optional[Iterable[TestExecution]] = None) -> None:
        self._executions: List[TestExecution] = []
        for execution in executions or []:
            self.add(execution)

    def add(self, execution: TestExecution) -> None:
        if not isinstance(execution, TestExecution):
            raise TypeError("Only TestExecution objects can be added to the history")
        self._executions.append(execution)

    def record(
        self,
        test_id: str,
        status: "ExecutionStatus | str",
        duration_ms: float = 0.0,
        error_message: Optional[str] = None,
        timestamp: Optional[datetime] = None,
    ) -> TestExecution:
        """Create a TestExecution from raw values, store it and return it."""
        execution = TestExecution(
            test_id=test_id,
            status=ExecutionStatus.parse(status),
            timestamp=timestamp or datetime.now(),
            duration_ms=duration_ms,
            error_message=error_message,
        )
        self.add(execution)
        return execution

    def for_test(self, test_id: str) -> List[TestExecution]:
        return [e for e in self._executions if e.test_id == test_id]

    def test_ids(self) -> List[str]:
        """Test IDs in the order they were first seen."""
        return list(dict.fromkeys(e.test_id for e in self._executions))

    def grouped(self) -> Dict[str, List[TestExecution]]:
        return {test_id: self.for_test(test_id) for test_id in self.test_ids()}

    def __len__(self) -> int:
        return len(self._executions)

    def __iter__(self):
        return iter(list(self._executions))
