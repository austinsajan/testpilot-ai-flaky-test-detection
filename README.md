# TestPilot AI – Flaky Test Detection (Module 5)

> **TestPilot AI** – An Intelligent Software Testing and Test Reliability Analysis Platform
> Domain: Artificial Intelligence, Software Engineering and Quality Assurance

| | |
|---|---|
| **Jira project** | https://testpilot-ai-team5.atlassian.net/jira/software/c/projects/TPAI/boards/3 (project key `TPAI`) |
| **GitHub repository** | https://github.com/austinsajan/testpilot-ai-flaky-test-detection |
| **Module** | Module 5 – Flaky Test Detection |
| **Team** | Team 5 |

---

## 1. Project description

TestPilot AI is a semester project by Team 5 that aims to help QA teams understand how trustworthy
their automated tests are. The platform is planned as six modules.

This repository is a **standalone, college-level implementation of Module 5: Flaky Test Detection**.
It re-runs test cases many times, records every execution, and works out which tests are reliable,
which are genuinely broken and which are *flaky* – passing sometimes and failing other times without
any code change. It then calculates a reliability score for every test and prints a reliability report.

It is not the complete TestPilot AI platform; it is built with plain Python 3 and pytest so the module
can be run, tested and demonstrated on its own.

## 2. Project objectives

- Re-execute selected test cases a configurable number of times.
- Record each individual execution result with its status and timestamp.
- Identify inconsistent PASS/FAIL outcomes and detect flaky test cases.
- Distinguish flaky tests from tests that are **consistently failing** (real bugs).
- Analyse execution patterns and flag likely timing, environment and dependency causes.
- Calculate a reliability score for each test.
- Generate a readable test reliability report.
- Manage the work with Jira and deliver it through a Git/GitHub feature-branch and Pull Request workflow.

## 3. Module overview

```
 test cases ──► RepeatedTestRunner ──► ExecutionHistory ──► Flaky detector ──► Report
               (run N times each)     (every run stored)   + reliability     (table / JSON)
```

| Component | File | Responsibility |
|---|---|---|
| Test result model | `app/models/test_result.py` | `TestExecution` (test ID, PASS/FAIL, timestamp, duration, error) and `ExecutionHistory` |
| Repeated execution | `app/execution/runner.py` | Runs each test case a configurable number of times and records every run separately |
| Flaky detection | `app/detection/flaky_detector.py` | Classifies histories, counts status changes, suggests suspected causes |
| Reliability scoring | `app/detection/reliability.py` | Reliability = successful ÷ total × 100, with empty-history handling |
| Results display | `app/reporting/report.py`, `app/main.py` | Builds the report table / JSON and provides the command-line interface |
| Demo suite | `app/sample_suite.py` | Realistic example tests: stable, consistently failing and flaky (timing, environment, dependency) |

### Classification rules

| Execution history | Classification |
|---|---|
| Every execution passed | **STABLE** |
| Every execution failed | **CONSISTENTLY FAILING** (never reported as flaky) |
| A mixture of PASS and FAIL | **FLAKY** |
| No executions recorded | **NO DATA** |

### Reliability score

```
Reliability Score = (Successful Executions / Total Executions) × 100
```

The score is rounded to two decimal places. An empty history has no meaningful score, so it is shown as
**N/A** instead of a misleading 0% or 100%.

## 4. Features

- Configurable number of repetitions (`--runs`), validated as a positive integer.
- Every execution recorded separately with test ID, status, timestamp, duration and error message.
- Three-way classification: STABLE / CONSISTENTLY FAILING / FLAKY (plus NO DATA).
- Execution pattern analysis: number of PASS↔FAIL status changes.
- Suspected cause hints for flaky tests – **Timing**, **Environment**, **Dependency** or **Unknown** –
  using whole-word keyword matching on failure messages.
- Reliability percentage and band (Reliable / Mostly reliable / Unreliable / Highly unreliable).
- Report as a table, as JSON (`--json`), or with the full execution history (`--history`).
- Reproducible runs with `--seed`.
- 71 automated pytest tests, including invalid-input cases.

## 5. Technologies used

| Technology | Purpose |
|---|---|
| Python 3 (standard library only for the application) | Implementation |
| pytest | Automated testing |
| Git | Version control, feature branches, merges |
| GitHub | Remote repository, Pull Request and code review |
| Jira Software (Scrum) | Epic, user stories, acceptance criteria, sprint tracking |
| Visual Studio Code / Windows terminal | Development and command-line demonstration |

## 6. Project folder structure

```
testpilot-ai-flaky-test-detection/
├── app/
│   ├── __init__.py
│   ├── main.py                  # command-line entry point
│   ├── sample_suite.py          # realistic demo test cases
│   ├── models/
│   │   ├── __init__.py
│   │   └── test_result.py       # TestExecution, ExecutionStatus, ExecutionHistory
│   ├── execution/
│   │   ├── __init__.py
│   │   └── runner.py            # RepeatedTestRunner
│   ├── detection/
│   │   ├── __init__.py
│   │   ├── flaky_detector.py    # classification, status changes, suspected causes
│   │   └── reliability.py       # reliability score and band
│   └── reporting/
│       ├── __init__.py
│       └── report.py            # report rows, table, summary, JSON
├── tests/
│   ├── conftest.py              # shared fixture to build execution histories
│   ├── test_test_result.py
│   ├── test_runner.py
│   ├── test_flaky_detector.py
│   ├── test_reliability.py
│   └── test_report_and_cli.py
├── pytest.ini
├── requirements.txt
├── .gitignore
└── README.md
```

The suggested structure from the assignment brief was extended with `app/execution/` (repeated
execution) and `app/reporting/` (results display) so that each Jira story maps to its own module.

## 7. Installation

Requirements: Python 3.10 or newer and Git.

```bash
git clone https://github.com/austinsajan/testpilot-ai-flaky-test-detection.git
cd testpilot-ai-flaky-test-detection
python -m pip install -r requirements.txt
```

(Optional) use a virtual environment first:

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux
```

## 8. Running the application

```bash
python -m app.main                       # 10 runs per test, random outcomes
python -m app.main --runs 20             # 20 runs per test
python -m app.main --runs 10 --seed 42   # reproducible run
python -m app.main --runs 5 --history    # also list every individual execution
python -m app.main --runs 10 --json      # machine-readable report
python -m app.main --help
```

## 9. Running the automated tests

```bash
python -m pytest            # quick summary
python -m pytest -v         # one line per test
```

Expected result: **71 passed**.

| Test file | What it checks |
|---|---|
| `test_test_result.py` | Recording ID/status/timestamp, history order, invalid IDs, statuses and durations |
| `test_runner.py` | Configured repetitions, separate records per run, exceptions/False count as FAIL, invalid repetitions |
| `test_flaky_detector.py` | All-pass → STABLE, all-fail → CONSISTENTLY FAILING, mixed → FLAKY, empty history, status changes, suspected causes, invalid input |
| `test_reliability.py` | 100%, 0%, mixed scores (70%, 50%, 66.67%, 90%), empty history → N/A, invalid input, bands |
| `test_report_and_cli.py` | Report fields, demo-suite classification, CLI table/JSON output, invalid `--runs` values |

## 10. Example output

`python -m app.main --runs 10 --seed 42`

```
TestPilot AI - Flaky Test Detection Report
Executions per test: 10 | Seed: 42

-------------------------+------+--------+--------+-------------+----------------------+-----------------
 Test Case ID            | Runs | Passed | Failed | Reliability | Classification       | Suspected Cause
-------------------------+------+--------+--------+-------------+----------------------+-----------------
 TC-001-login-valid      | 10   | 10     | 0      | 100.00%     | STABLE               | -
 TC-002-cart-total       | 10   | 10     | 0      | 100.00%     | STABLE               | -
 TC-003-discount-expired | 10   | 0      | 10     | 0.00%       | CONSISTENTLY FAILING | -
 TC-004-payment-gateway  | 10   | 8      | 2      | 80.00%      | FLAKY                | Timing
 TC-005-report-locale    | 10   | 8      | 2      | 80.00%      | FLAKY                | Environment
 TC-006-inventory-sync   | 10   | 7      | 3      | 70.00%      | FLAKY                | Dependency
-------------------------+------+--------+--------+-------------+----------------------+-----------------

Tests analysed: 6 | Stable: 2 | Consistently failing: 1 | Flaky: 3
Flaky tests: TC-004-payment-gateway, TC-005-report-locale, TC-006-inventory-sync
```

How to read it:
- **TC-003** fails every time because of a genuine (deliberate) bug, so it is *consistently failing*, not flaky.
- **TC-004** times out when simulated gateway latency exceeds 2 s → flaky, suspected cause *Timing*.
- **TC-005** depends on the build agent's locale → flaky, suspected cause *Environment*.
- **TC-006** depends on an occasionally unavailable external service → flaky, suspected cause *Dependency*.

## 11. Team members

TestPilot AI is the semester project of **Team 5**:

| Name | Register No. |
|---|---|
| Alisha Sajeev | 2341601 |
| Anzil Sultan | 2341608 |
| Austin C Sajan | 2341613 |

## 12. Contributions

This DevOps assignment (Module 5 implementation, Jira, Git and GitHub work) was completed
**individually by Austin C Sajan (2341613)**. All Jira issues are assigned to Austin, and every commit,
branch and the Pull Request in this repository were made from Austin's account.

| Member | Contribution to this repository |
|---|---|
| Austin C Sajan (2341613) | Jira project setup (Epic, stories, acceptance criteria, sprint); Git repository, commits, feature branches and merges; GitHub repository, Pull Request #1 and review fix; Module 5 code, tests and documentation. Development was assisted by an AI coding assistant (Claude). |
| Alisha Sajeev (2341601) | Team 5 member on the wider TestPilot AI semester project; no commits to this individual assignment repository. |
| Anzil Sultan (2341608) | Team 5 member on the wider TestPilot AI semester project; no commits to this individual assignment repository. |

## 13. Jira project management

Jira project: **TestPilot AI** (key `TPAI`, Scrum) –
https://testpilot-ai-team5.atlassian.net/jira/software/c/projects/TPAI/boards/3

Sprints: **Sprint 1 - Flaky Test Detection** (TPAI-2 to TPAI-7, completed) and **Sprint 2 - Documentation** (TPAI-8)

| Issue | Type | Summary | Delivered in |
|---|---|---|---|
| [TPAI-1](https://testpilot-ai-team5.atlassian.net/browse/TPAI-1) | Epic | Flaky Test Detection Module | – |
| [TPAI-2](https://testpilot-ai-team5.atlassian.net/browse/TPAI-2) | Task | Design Flaky Test Detection Structure | `ee734c3` on `main` |
| [TPAI-3](https://testpilot-ai-team5.atlassian.net/browse/TPAI-3) | Story | Implement Test Result Collection | `b04758b` on `main` |
| [TPAI-4](https://testpilot-ai-team5.atlassian.net/browse/TPAI-4) | Story | Implement Repeated Test Execution | `feature/TPAI-4-repeated-test-execution`, local merge `e407cdb` |
| [TPAI-5](https://testpilot-ai-team5.atlassian.net/browse/TPAI-5) | Story | Implement Flaky Test Detection Logic | `feature/TPAI-5-flaky-test-detection`, [PR #1](https://github.com/austinsajan/testpilot-ai-flaky-test-detection/pull/1) |
| [TPAI-6](https://testpilot-ai-team5.atlassian.net/browse/TPAI-6) | Story | Calculate Test Reliability Score | `feature/TPAI-6-reliability-score`, local merge `c53ce82` |
| [TPAI-7](https://testpilot-ai-team5.atlassian.net/browse/TPAI-7) | Story | Develop Flaky Test Results Display | `feature/TPAI-7-results-display` |
| [TPAI-8](https://testpilot-ai-team5.atlassian.net/browse/TPAI-8) | Task | Add branch listing, commit history and PR evidence to README | `feature/TPAI-8-readme-evidence`, PR #2 |

Every story has a user story statement and acceptance criteria in its Jira description.

## 14. Branching strategy

- **`main`** – always contains working, tested code. No feature is developed directly on `main`
  after the initial structure and model commits.
- **Feature branches** – one per Jira story, named `feature/<JIRA-KEY>-<short-description>`:
  - `feature/TPAI-4-repeated-test-execution`
  - `feature/TPAI-5-flaky-test-detection`
  - `feature/TPAI-6-reliability-score`
  - `feature/TPAI-7-results-display`
  - `feature/TPAI-8-readme-evidence`
- **Commit messages** start with the Jira key, e.g. `TPAI-6 Calculate test reliability score with empty-history handling`.
- Feature branches are merged with `git merge --no-ff` (or through a GitHub Pull Request) so each
  feature appears as a visible merge in the history. Branches are kept on GitHub as a record.

## 15. Pull Request workflow

1. Create a feature branch from an up-to-date `main` and commit the work with the Jira key in each message.
2. Run `python -m pytest` locally; all tests must pass.
3. Push the branch: `git push -u origin feature/<JIRA-KEY>-<description>`.
4. Open a Pull Request to `main` titled `<JIRA-KEY> <summary>`, with a description covering objective,
   implemented functionality, files changed, tests performed, expected behaviour and the Jira link.
5. Review the actual diff, check out the branch and run the tests.
6. Address review feedback with new commits on the same branch (they appear in the PR automatically).
7. Merge with a merge commit after approval, then `git pull` on local `main`.
8. Move the Jira issue to **Done** with the commit / PR reference.

Example – [Pull Request #1: TPAI-5 Implement flaky test detection logic](https://github.com/austinsajan/testpilot-ai-flaky-test-detection/pull/1):
the review found that cause keywords matched inside other words ("stack t**race**" → Timing,
"r**api**d" → Dependency). The fix (`d4d777a`) added whole-word matching and four new tests; after
re-review the PR was merged into `main` as `76316f2`.

## 16. Repository branch listing

Output of `git branch -a` (local and remote branches):

```
  feature/TPAI-4-repeated-test-execution
  feature/TPAI-5-flaky-test-detection
  feature/TPAI-6-reliability-score
  feature/TPAI-7-results-display
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/feature/TPAI-4-repeated-test-execution
  remotes/origin/feature/TPAI-5-flaky-test-detection
  remotes/origin/feature/TPAI-6-reliability-score
  remotes/origin/feature/TPAI-7-results-display
  remotes/origin/main
```

Live list: https://github.com/austinsajan/testpilot-ai-flaky-test-detection/branches

![GitHub branch listing](docs/screenshots/github_branches.jpg)

## 17. Commit history

Output of `git log --oneline --graph` on `main` (up to the TPAI-7 merge):

```
*   a11ec41 Merge branch 'feature/TPAI-7-results-display' (TPAI-7)
|\
| * e8e9c5e TPAI-7 Add complete README with setup, usage, workflow and Jira links
| * 1a2e7ab TPAI-7 Develop flaky test results display and command-line interface
|/
*   c53ce82 Merge branch 'feature/TPAI-6-reliability-score' (TPAI-6)
|\
| * 4bf3757 TPAI-6 Calculate test reliability score with empty-history handling
|/
*   76316f2 Merge pull request #1: TPAI-5 Implement flaky test detection logic
|\
| * d4d777a TPAI-5 Fix cause keyword matching to whole-word prefixes (review feedback)
| * 5827381 TPAI-5 Implement flaky test detection logic with pattern analysis
|/
*   e407cdb Merge branch 'feature/TPAI-4-repeated-test-execution' (TPAI-4)
|\
| * e967d14 TPAI-4 Implement repeated test execution with configurable repetitions
|/
* b04758b TPAI-3 Implement test result collection with execution history
* ee734c3 TPAI-2 Set up project structure for flaky test detection module
```

Full, up-to-date history: https://github.com/austinsajan/testpilot-ai-flaky-test-detection/commits/main

## 18. Pull Request evidence

[Pull Request #1 – TPAI-5 Implement flaky test detection logic](https://github.com/austinsajan/testpilot-ai-flaky-test-detection/pull/1)

**Pull Request details and description**

![Pull Request #1 details](docs/screenshots/pr1_details.jpg)

**Merged Pull Request**

![Pull Request #1 merged](docs/screenshots/pr1_merged.jpg)
