import pytest

from app.detection.flaky_detector import (
    Classification,
    analyse,
    classify,
    count_status_changes,
    suspected_causes,
)


def test_all_pass_is_stable(make_history):
    assert classify(make_history("PPPPPPPPPP")) is Classification.STABLE


def test_all_fail_is_consistently_failing_not_flaky(make_history):
    result = analyse("TC-BUG", make_history("FFFFFFFFFF"))
    assert result.classification is Classification.CONSISTENTLY_FAILING
    assert not result.is_flaky


@pytest.mark.parametrize("pattern", ["PF", "FP", "PPPPPPPPPF", "FFFFFFFFFP", "PFPFPF"])
def test_mixed_outcomes_are_flaky(make_history, pattern):
    assert classify(make_history(pattern)) is Classification.FLAKY


def test_single_run_is_never_flaky(make_history):
    assert classify(make_history("P")) is Classification.STABLE
    assert classify(make_history("F")) is Classification.CONSISTENTLY_FAILING


def test_empty_history_is_no_data():
    result = analyse("TC-NONE", [])
    assert result.classification is Classification.NO_DATA
    assert (result.total, result.passed, result.failed) == (0, 0, 0)


def test_counts_in_result(make_history):
    result = analyse("TC-X", make_history("PPFPF"))
    assert (result.total, result.passed, result.failed) == (5, 3, 2)


def test_status_changes_counted(make_history):
    assert count_status_changes(make_history("PPPP")) == 0
    assert count_status_changes(make_history("PFPF")) == 3
    assert count_status_changes(make_history("PPFF")) == 1


@pytest.mark.parametrize(
    "message, cause",
    [
        ("TimeoutError: gateway timed out after 2.4s", "Timing"),
        ("AssertionError: Locale config de_DE changed number format", "Environment"),
        ("ConnectionError: Inventory service unavailable", "Dependency"),
    ],
)
def test_suspected_cause_from_failure_message(make_history, message, cause):
    assert cause in suspected_causes(make_history("PFPF", errors=message))


def test_unknown_cause_when_message_has_no_hint(make_history):
    assert suspected_causes(make_history("PF", errors="AssertionError: 3 != 4")) == ["Unknown"]


@pytest.mark.parametrize(
    "message",
    [
        "AssertionError: see stack trace above",  # 'trace' must not match 'race'
        "ValueError: rapid retry count wrong",  # 'rapid' must not match 'api'
        "AssertionError: capital city mismatch",  # 'capital' must not match 'api'
    ],
)
def test_keywords_must_start_a_word(make_history, message):
    assert suspected_causes(make_history("PF", errors=message)) == ["Unknown"]


def test_exception_names_still_detected(make_history):
    assert suspected_causes(make_history("PF", errors="TimeoutError: no response")) == ["Timing"]
    assert suspected_causes(make_history("PF", errors="ConnectionError: reset by peer")) == ["Dependency"]


def test_causes_only_reported_for_flaky_tests(make_history):
    result = analyse("TC-BUG", make_history("FFF", errors="TimeoutError: timed out"))
    assert result.suspected_causes == []


@pytest.mark.parametrize("bad", [None, "PPF", [1, 2, 3], [{"status": "PASS"}]])
def test_invalid_input_rejected(bad):
    with pytest.raises(TypeError):
        classify(bad)
