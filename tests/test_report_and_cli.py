import json
import random

import pytest

from app.execution.runner import RepeatedTestRunner
from app.main import main
from app.models.test_result import ExecutionHistory
from app.reporting.report import build_report, format_table
from app.sample_suite import build_demo_suite


def test_report_rows_contain_required_fields():
    history = ExecutionHistory()
    for s in ["PASS", "FAIL", "PASS", "PASS"]:
        history.record("TC-FLAKY", s, error_message=None if s == "PASS" else "TimeoutError: timed out")
    rows = build_report(history)
    assert rows[0]["test_id"] == "TC-FLAKY"
    assert (rows[0]["runs"], rows[0]["passed"], rows[0]["failed"]) == (4, 3, 1)
    assert rows[0]["reliability"] == 75.0
    assert rows[0]["classification"] == "FLAKY"
    table = format_table(rows)
    for header in ["Test Case ID", "Runs", "Passed", "Failed", "Reliability", "Classification"]:
        assert header in table
    assert "75.00%" in table


def test_demo_suite_classifies_known_tests():
    runner = RepeatedTestRunner(repetitions=30)
    rows = {r["test_id"]: r for r in build_report(runner.run_suite(build_demo_suite(random.Random(42))))}
    assert rows["TC-001-login-valid"]["classification"] == "STABLE"
    assert rows["TC-002-cart-total"]["classification"] == "STABLE"
    assert rows["TC-003-discount-expired"]["classification"] == "CONSISTENTLY FAILING"
    for flaky in ["TC-004-payment-gateway", "TC-005-report-locale", "TC-006-inventory-sync"]:
        assert rows[flaky]["classification"] == "FLAKY"


def test_cli_prints_table(capsys):
    assert main(["--runs", "5", "--seed", "1"]) == 0
    out = capsys.readouterr().out
    assert "Flaky Test Detection Report" in out
    assert "TC-003-discount-expired" in out


def test_cli_json_output(capsys):
    main(["--runs", "3", "--seed", "1", "--json"])
    data = json.loads(capsys.readouterr().out)
    assert len(data) == 6


@pytest.mark.parametrize("bad", ["0", "-2", "abc"])
def test_cli_rejects_invalid_runs(bad):
    with pytest.raises(SystemExit):
        main(["--runs", bad])
