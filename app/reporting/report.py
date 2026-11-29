"""Builds and prints the test reliability report."""

from __future__ import annotations

import json
from typing import Dict, List

from app.detection.flaky_detector import DetectionResult, analyse
from app.detection.reliability import reliability_band, reliability_score
from app.models.test_result import ExecutionHistory

COLUMNS = ["Test Case ID", "Runs", "Passed", "Failed", "Reliability", "Classification", "Suspected Cause"]


def build_report(history: ExecutionHistory) -> List[Dict[str, object]]:
    rows = []
    for test_id, executions in history.grouped().items():
        result: DetectionResult = analyse(test_id, executions)
        score = reliability_score(executions)
        rows.append(
            {
                "test_id": test_id,
                "runs": result.total,
                "passed": result.passed,
                "failed": result.failed,
                "reliability": score,
                "band": reliability_band(score),
                "classification": result.classification.value,
                "status_changes": result.status_changes,
                "suspected_causes": result.suspected_causes,
            }
        )
    return rows


def _fmt_score(score) -> str:
    return "N/A" if score is None else f"{score:.2f}%"


def format_table(rows: List[Dict[str, object]]) -> str:
    table = [
        [
            str(r["test_id"]),
            str(r["runs"]),
            str(r["passed"]),
            str(r["failed"]),
            _fmt_score(r["reliability"]),
            str(r["classification"]),
            ", ".join(r["suspected_causes"]) or "-",
        ]
        for r in rows
    ]
    widths = [max(len(h), *(len(row[i]) for row in table)) if table else len(h) for i, h in enumerate(COLUMNS)]
    line = "+".join("-" * (w + 2) for w in widths)
    out = [
        line,
        "|".join(f" {h:<{w}} " for h, w in zip(COLUMNS, widths)),
        line,
    ]
    out += ["|".join(f" {c:<{w}} " for c, w in zip(row, widths)) for row in table]
    out.append(line)
    return "\n".join(out)


def summary(rows: List[Dict[str, object]]) -> str:
    flaky = [r["test_id"] for r in rows if r["classification"] == "FLAKY"]
    failing = [r["test_id"] for r in rows if r["classification"] == "CONSISTENTLY FAILING"]
    stable = [r["test_id"] for r in rows if r["classification"] == "STABLE"]
    return (
        f"Tests analysed: {len(rows)} | Stable: {len(stable)} | "
        f"Consistently failing: {len(failing)} | Flaky: {len(flaky)}\n"
        f"Flaky tests: {', '.join(flaky) if flaky else 'none'}"
    )


def to_json(rows: List[Dict[str, object]]) -> str:
    return json.dumps(rows, indent=2)
