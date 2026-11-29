"""Classifies a test's execution history as stable, consistently failing or flaky."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Sequence

from app.models.test_result import TestExecution


class Classification(str, Enum):
    STABLE = "STABLE"
    CONSISTENTLY_FAILING = "CONSISTENTLY FAILING"
    FLAKY = "FLAKY"
    NO_DATA = "NO DATA"


# Keywords in failure messages that hint at the kind of flakiness.
CAUSE_KEYWORDS = {
    "Timing": ("timeout", "timed out", "deadline", "too slow", "race"),
    "Environment": ("environment", "env var", "permission", "disk", "locale", "config"),
    "Dependency": ("connection", "network", "service", "unavailable", "refused", "dns", "api"),
}


@dataclass
class DetectionResult:
    test_id: str
    classification: Classification
    total: int
    passed: int
    failed: int
    status_changes: int = 0
    suspected_causes: List[str] = field(default_factory=list)

    @property
    def is_flaky(self) -> bool:
        return self.classification is Classification.FLAKY


def _validate(executions: Sequence[TestExecution]) -> None:
    if executions is None or isinstance(executions, (str, bytes)):
        raise TypeError("executions must be a list of TestExecution objects")
    for item in executions:
        if not isinstance(item, TestExecution):
            raise TypeError("executions must contain only TestExecution objects")


def classify(executions: Sequence[TestExecution]) -> Classification:
    """STABLE if every run passed, CONSISTENTLY FAILING if every run failed,
    FLAKY if there is a mix, NO DATA if there are no runs."""
    _validate(executions)
    if not executions:
        return Classification.NO_DATA
    passed = sum(1 for e in executions if e.passed)
    if passed == len(executions):
        return Classification.STABLE
    if passed == 0:
        return Classification.CONSISTENTLY_FAILING
    return Classification.FLAKY


def count_status_changes(executions: Sequence[TestExecution]) -> int:
    """How many times the outcome flipped between consecutive runs."""
    _validate(executions)
    ordered = sorted(executions, key=lambda e: e.timestamp)
    return sum(1 for a, b in zip(ordered, ordered[1:]) if a.status != b.status)


def _mentions(text: str, keyword: str) -> bool:
    """True if a word in `text` starts with `keyword`.

    'race' does not match 'trace' and 'api' does not match 'rapid', but 'timeout'
    still matches 'TimeoutError' and 'connection' matches 'ConnectionError'.
    """
    return re.search(rf"\b{re.escape(keyword)}", text) is not None


def suspected_causes(executions: Sequence[TestExecution]) -> List[str]:
    """Look at failure messages for hints of timing, environment or dependency problems."""
    _validate(executions)
    messages = " ".join((e.error_message or "").lower() for e in executions if not e.passed)
    causes = [
        cause for cause, words in CAUSE_KEYWORDS.items() if any(_mentions(messages, w) for w in words)
    ]
    return causes or (["Unknown"] if messages.strip() else [])


def analyse(test_id: str, executions: Sequence[TestExecution]) -> DetectionResult:
    classification = classify(executions)
    passed = sum(1 for e in executions if e.passed)
    return DetectionResult(
        test_id=test_id,
        classification=classification,
        total=len(executions),
        passed=passed,
        failed=len(executions) - passed,
        status_changes=count_status_changes(executions),
        suspected_causes=suspected_causes(executions) if classification is Classification.FLAKY else [],
    )
