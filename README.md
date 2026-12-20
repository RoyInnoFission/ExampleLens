# ExampleLens

ExampleLens selects examples for a partial test oracle. Given a finite family of possible behaviours, the oracle predicts a test result only if all behaviours consistent with the labels agree. The selection algorithm maximizes the number of predictions protected against one incorrect answer.

## Reproduce the 11.0–12.0 studies

Use Python 3.12.10 in an isolated environment. Run from the repository root. These offline checks need no target installations or registry access.

~~~sh
python -m pip install numpy==2.2.6 pandas==2.2.3
python -B replication/ABC/v11/verify_release.py
python -B replication/DE/v11/transfer_text/verify_text.py
python -B replication/UFG/v12/verify12.py --full
~~~

| Version | Study | Where to start |
| --- | --- | --- |
| 11.0 | Calendar, statistics and rounding | [Oracle and offline replay](replication/ABC/v11/README.md) · [Overlap audit](replication/ABC/v11/STATUS.md) |
| 11.1 | Text boundaries, context and emoji | [Text checks](replication/DE/v11/transfer_text/README.md) |
| 12.0 | Independent Unicode segmentation, library contracts and JSON edits | [Protocols and replay](replication/UFG/v12/README.md) · [Source evidence](replication/UFG/v12/evidence.csv) · [Robustness](replication/UFG/v12/repair-robustness.csv) |

The directories are separate reproducible snapshots. Keep each snapshot's imported modules in place. See [the package index](replication/README.txt) and [checksums](replication/SHA256SUMS.txt).

### Interpreting the results

With one possible label error, exact selection protected 4,959 of 7,335 rounding positions. Pair separation protected 4,577, but did better on the observed rounding regression. In the new library and JSON studies the methods tied on all 936 repair-related occurrences. The 74 additional successes over taking the first eight labels came from one arithmetic change. The 18 release transitions represent 15 provisional repair groups across eight projects. The studies do not estimate recall over all historical bugs.

## Previous scheduler

**[ExampleLens 9.0](v9/)** ranks regression tests under a limited execution budget and estimates expected results from peer observations. It runs locally with two included LightGBM models.

### Run version 9.0

From the repository root, use Python 3.12 in a fresh virtual environment.

~~~sh
python -m pip install -r v9/requirements.txt
python -B v9/examplelens9.py v9/issue.json
python -B v9/examplelens9.py v9/observations.json
python -B -m unittest discover -s v9
~~~

See the [input formats and limitations](v9/README.md). The first example recommends tests to run. The second shows how the tool handles agreement, uncertainty and abstention.

## Earlier experiments

**How small a change to a passing input will expose a difference?** ExampleLens edits numeric examples, executes both versions of a function and records the first input that distinguishes them. It can compare two API options or test a historical fix against its parent revision.

[Run a case](#run-a-case) · [Experiment guide](EXPERIMENTS.md) · [Commit pairs](v3/commits.csv) · [Results by method](v3/methods.csv) · [Individual cases](v3/eligible.csv)

## A regression you can replay

An older implementation of [Underscore's index search](https://github.com/jashkenas/underscore/commit/eade422174c8eaf5f54af68f48bce701cf7674cc) returned an index relative to a slice when looking for NaN. Ask for the first NaN starting at position one.

| Input | Parent | Fix | Expected |
|---|---:|---:|---:|
| [2, 2, 2, 2] | −1 | −1 | −1 |
| [NaN, 2, 2, 2] | −1 | −1 | −1 |
| [2, NaN, 2, 2] | 0 | 1 | 1 |

Where the edit lands matters. Version 2.0 tried the second position on attempt two. Version 3.0 explored other features before repeating the missing-value edit and needed six attempts. A four-edit cap therefore changes the outcome.

## What the experiments found

The adaptive planner was frozen before collecting 15 JavaScript parent/fix pairs from five projects. Fourteen reproduced the expected failure. One passed on both revisions and remains a negative control. The comparison below includes only initially correct, matching inputs for confirmed fixes.

| Search method | Fixed seeds, out of 19 | Examples from pre-fix revisions, out of 20 |
|---|---:|---:|
| ExampleLens 3.0 | 10 | 5 |
| ExampleLens 2.0 | 12 | 5 |
| Static feature ranking | 12 | 5 |
| Cartesian order | 9 | 4 |
| Uniform random, 30 runs | 7.83 | 2.43 |
| Exhaustive search, no four-edit cap | 13 | 8 |

Both versions found the same **three additional distinct faults** in each group. All three involved missing values. The two groups overlap, so their totals must stay separate. Version 2.0 received a task rule chosen after inspecting the fixes. Version 3.0 selected features automatically. Both used the same allowed edits. See the [experimental controls and limitations](EXPERIMENTS.md#historical-evaluation).

## Run a case

Use CPython 3.12.10 with assertions enabled. The following PowerShell commands start in a fresh checkout. No activation script is required.

~~~powershell
git clone https://github.com/RoyInnoFission/ExampleLens.git
Set-Location ExampleLens
python -B verify_release.py
python -m venv v2\.venv
$py = (Resolve-Path .\v2\.venv\Scripts\python.exe).Path
& $py -m pip install -r v2\extras-lock.txt
& $py -B v3\examplelens3.py index --seed 1 --limit 4
& $py -B v3\examplelens3.py index --seed 1 --limit 6
~~~

The first trace ends with **unresolved**. The second ends with **exposed**. JSON null in a numeric input represents NaN. By default the CLI reads recorded observations. For fresh execution on the original modules, follow the [live replay instructions](v3/README.md#execute-the-actual-revisions) using Node.js 24.24.0 and the pinned GitHub source files.

### Verify the release

~~~powershell
& $py -B verify_release.py --replay
~~~

The standard-library check verifies [SHA-256 hashes](SHA256SUMS). The optional replay runs tests and regenerates selected result tables in a temporary copy using the installed dependencies. It needs neither a model nor network access. It checks recorded executions and search decisions. Live historical executions, source collection, fresh model inference and timed generator runs have separate instructions.

## Explore the project

| Folder | Research question | Start here |
|---|---|---|
| [Pilot](v1/pilot/) | Does the example show what a Python option does? | [Original cases](v1/pilot/cases.json) |
| [Version 1](v1/) | Which edits expose an API option or axis change? | [Holdout comparison](v1/reports/holdout/comparison.md) · [Local Qwen trial](v1/reports/model-study.md) |
| [Version 2](v2/) | How often can a bounded search find a minimum-cost contrast? | [Protocol](v2/protocol.md) · [1,480 assignments](v2/results/manifest.csv) · [Comparisons](v2/results/comparison.csv) |
| [Tool comparisons](v2/validation/) | Which changed defaults are detected by developer suites, Pynguin and archived AmPyfier tests? | [27 changes](v2/validation/evidence/panel.csv) |
| [Python historical study](v2/validation/paired/) | Do edits expose failures on real parent revisions? | [Commit evidence](v2/validation/paired/bugs.csv) · [Per-input outcomes](v2/validation/paired/seeds.csv) |
| [Version 3](v3/) | Do diversity, feedback and shared budgets find more historical faults? | [Planner](v3/lens3.py) · [Protocol](v3/protocol.md) · [Search traces](v3/scores.json) |

Keep the folders together. Version 3 imports the original version 2 candidate generator. The project preserves original line endings for the frozen studies. Use a fresh copy when running scripts that rewrite experimental outputs.

These measurements describe bounded test amplification. Neither a changed option result nor a high case count establishes a software defect without a correctness check. The [experiment guide](EXPERIMENTS.md) explains the datasets, denominators, baselines and scope of each claim.
