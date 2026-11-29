import itertools

import pytest

from app.execution.runner import RepeatedTestRunner
from app.models.test_result import ExecutionStatus


def test_runs_test_configured_number_of_times():
    calls = []
    runner = RepeatedTestRunner(repetitions=7)
    results = runner.run("TC-001", lambda: calls.append(1))
    assert len(calls) == 7
    assert len(results) == 7
    assert len(runner.history) == 7


def test_each_execution_recorded_separately_with_outcome():
    outcomes = itertools.cycle([True, False])  # pass, fail, pass, fail...

    def alternating():
        assert next(outcomes)

    runner = RepeatedTestRunner(repetitions=4)
    results = runner.run("TC-ALT", alternating)
    assert [r.status for r in results] == [
        ExecutionStatus.PASS,
        ExecutionStatus.FAIL,
        ExecutionStatus.PASS,
        ExecutionStatus.FAIL,
    ]
    assert results[1].error_message.startswith("AssertionError")


def test_exception_and_false_return_both_count_as_fail():
    runner = RepeatedTestRunner(repetitions=1)
    assert runner.run("TC-RAISE", lambda: 1 / 0)[0].status is ExecutionStatus.FAIL
    assert runner.run("TC-FALSE", lambda: False)[0].status is ExecutionStatus.FAIL


def test_run_suite_collects_all_tests():
    runner = RepeatedTestRunner(repetitions=3)
    history = runner.run_suite({"A": lambda: None, "B": lambda: None})
    assert history.test_ids() == ["A", "B"]
    assert len(history) == 6


@pytest.mark.parametrize("bad", [0, -5])
def test_repetitions_must_be_positive(bad):
    with pytest.raises(ValueError):
        RepeatedTestRunner(repetitions=bad)


@pytest.mark.parametrize("bad", ["10", 2.5, True, None])
def test_repetitions_must_be_integer(bad):
    with pytest.raises(TypeError):
        RepeatedTestRunner(repetitions=bad)


def test_non_callable_test_case_rejected():
    with pytest.raises(TypeError):
        RepeatedTestRunner(repetitions=1).run("TC-001", "not a function")


def test_empty_suite_rejected():
    with pytest.raises(ValueError):
        RepeatedTestRunner().run_suite({})
