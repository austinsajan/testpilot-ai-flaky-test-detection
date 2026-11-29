"""Reliability score = (successful executions / total executions) x 100."""

from __future__ import annotations

from typing import Optional, Sequence

from app.models.test_result import TestExecution


def reliability_score(executions: Sequence[TestExecution]) -> Optional[float]:
    """Return the reliability percentage rounded to 2 decimals.

    An empty history has no meaningful score, so None is returned rather than
    pretending the test is 0% or 100% reliable.
    """
    if executions is None or isinstance(executions, (str, bytes)):
        raise TypeError("executions must be a list of TestExecution objects")
    if any(not isinstance(e, TestExecution) for e in executions):
        raise TypeError("executions must contain only TestExecution objects")
    total = len(executions)
    if total == 0:
        return None
    successful = sum(1 for e in executions if e.passed)
    return round(successful / total * 100, 2)


def reliability_band(score: Optional[float]) -> str:
    """Human-readable band for a score."""
    if score is None:
        return "N/A"
    if not 0 <= score <= 100:
        raise ValueError("score must be between 0 and 100")
    if score == 100:
        return "Reliable"
    if score >= 80:
        return "Mostly reliable"
    if score >= 50:
        return "Unreliable"
    return "Highly unreliable"
