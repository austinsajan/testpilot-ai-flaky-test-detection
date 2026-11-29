from datetime import datetime

import pytest

from app.models.test_result import ExecutionHistory, ExecutionStatus, TestExecution


def test_record_stores_id_status_and_timestamp():
    history = ExecutionHistory()
    when = datetime(2026, 11, 29, 9, 30)
    e = history.record("TC-001", "pass", duration_ms=12.5, timestamp=when)
    assert e.test_id == "TC-001"
    assert e.status is ExecutionStatus.PASS
    assert e.timestamp == when
    assert len(history) == 1


def test_history_keeps_every_execution_in_order():
    history = ExecutionHistory()
    for status in ["PASS", "FAIL", "PASS"]:
        history.record("TC-001", status)
    history.record("TC-002", "FAIL")
    assert [e.status.value for e in history.for_test("TC-001")] == ["PASS", "FAIL", "PASS"]
    assert history.test_ids() == ["TC-001", "TC-002"]


@pytest.mark.parametrize("bad", ["", "   ", None, 42])
def test_invalid_test_id_rejected(bad):
    with pytest.raises(ValueError):
        TestExecution(test_id=bad, status=ExecutionStatus.PASS)


@pytest.mark.parametrize("bad", ["SKIPPED", "ok", 1, None])
def test_invalid_status_rejected(bad):
    with pytest.raises(ValueError):
        TestExecution(test_id="TC-001", status=bad)


def test_negative_duration_rejected():
    with pytest.raises(ValueError):
        TestExecution(test_id="TC-001", status="PASS", duration_ms=-1)


def test_history_only_accepts_test_executions():
    with pytest.raises(TypeError):
        ExecutionHistory().add({"test_id": "TC-001", "status": "PASS"})
