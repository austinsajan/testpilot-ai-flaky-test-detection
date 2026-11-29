"""Command-line entry point: python -m app.main --runs 10 --seed 42"""

from __future__ import annotations

import argparse
import random
import sys
from typing import List, Optional

from app.execution.runner import RepeatedTestRunner
from app.reporting.report import build_report, format_table, summary, to_json
from app.sample_suite import build_demo_suite


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"{value!r} is not a whole number")
    if number < 1:
        raise argparse.ArgumentTypeError("number of runs must be at least 1")
    return number


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="TestPilot AI - Module 5: Flaky Test Detection",
    )
    parser.add_argument("--runs", type=positive_int, default=10, help="executions per test case (default 10)")
    parser.add_argument("--seed", type=int, default=None, help="random seed for a reproducible run")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--history", action="store_true", help="also print every individual execution")
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(argv)
    rng = random.Random(args.seed)
    runner = RepeatedTestRunner(repetitions=args.runs)
    history = runner.run_suite(build_demo_suite(rng))
    rows = build_report(history)

    if args.json:
        print(to_json(rows))
        return 0

    print("TestPilot AI - Flaky Test Detection Report")
    print(f"Executions per test: {args.runs}" + (f" | Seed: {args.seed}" if args.seed is not None else ""))
    if args.history:
        print("\nExecution history:")
        for e in history:
            note = f"  ({e.error_message})" if e.error_message else ""
            print(f"  {e.timestamp:%H:%M:%S.%f}  {e.test_id:<26} {e.status.value}{note}")
    print()
    print(format_table(rows))
    print()
    print(summary(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
