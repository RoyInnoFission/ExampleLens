# ExampleLens 2.0 | Cost-ordered input edits

For the new paired-commit study, go to validation/paired/README.md. The 14 confirmed fixes are reference checks. The four-edit planner found no failures on eligible seeds in either arm.

For the historical screen, three release suites and tool comparisons see validation/README.md. The archived evidence can be checked offline with validation/audit.py. See the [experiment guide](../EXPERIMENTS.md) for comparisons across versions.

This is a research package for generating and checking small changes to numeric inputs that distinguish two API option settings. The scripts are standalone and leave the ExampleLens 1.0 experiment untouched. The release contains data and results, never virtual environments or model weights.

## Quick start on Windows

Use a fresh extraction, a Python 3.12.10 interpreter and PowerShell. Run from this folder. Byte hashes require the original line endings. No activation script is needed.

    python -m venv .venv
    .\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r extras-lock.txt
    .\.venv\Scripts\python.exe examplelens2.py --list
    .\.venv\Scripts\python.exe examplelens2.py pandas.Series.rank:method 1 2 2.5 3.25 --limit 4
    .\.venv\Scripts\python.exe examplelens2.py numpy.quantile:method 1 2 1 0 0 0 0
    .\.venv\Scripts\python.exe -m unittest -v test_study
    .\.venv\Scripts\python.exe regression.py

A query tests both settings on one candidate. 'exhausted' means no success in this edit set. 'unresolved' indicates that the search budget ran out. Missing values are encoded as the string nan in snapshots. Snapshot tests preserve one setting chosen by the study. Before using one as a correctness test, check the required setting and output against your specification. Only use these tools for the registered numerical operations. Repository code and arbitrary user expressions are not accepted.

## Replay and integrity

    .\.venv\Scripts\python.exe reproduce.py

This non-destructive command runs a temporary copy of the locked study, checks all trial fields except elapsed time, generates the CSVs and tests, and replays the developer subset, suite selection and legacy comparison. It uses the bundled data. On this machine the extended environment also reproduced the original primary trial outcomes. Use requirements.txt for the smaller original primary environment. The optional extensions add Bottleneck and pytest. File verification uses results/lock.json. Do not run study.py lock on the bundled study.

Run timing.py separately to measure your machine. It replaces the timing report. The seed placed first in each random baseline shares the same integer seed across equal-sized domains. The expected uniform count under sampling without replacement is 786.98 across the 920 eligible cases.

## Reproduce the historical checks

Separate dependencies are required so the historical versions never replace the main environment's pandas or NumPy. Install into fresh, empty target directories inside this folder.

    .\.venv\Scripts\python.exe -m pip install --only-binary=:all: --no-deps --target .history/old pandas==2.1.4 numpy==1.26.4
    .\.venv\Scripts\python.exe -m pip install --only-binary=:all: --no-deps --target .history/fixed pandas==2.3.3
    .\.venv\Scripts\python.exe history.py --run
    .\.venv\Scripts\python.exe transfer_history.py

The subprocesses load the two releases with a common NumPy. The eight transfer adapters were selected with knowledge of the defects. Do not mix them with the 37 manual checks. The historical sources are the [pandas 2.2.0 release notes](https://pandas.pydata.org/docs/whatsnew/v2.2.0.html) and issue numbers in results/history.json, each corresponding to https://github.com/pandas-dev/pandas/issues/ followed by the number. Probes are independently written, sometimes partial reconstructions of the report.

## Artifact map

- protocol.md and results/lock.json record the prospective core design. The hash was local and has no external timestamp. Later validation, timing, exact baseline calculation, real-version checks and other extensions are exploratory.
- collect.py fetches source archives using PyPI version metadata and verifies the published SHA-256. It reads .py files without executing any source. To repeat just the collection, run a copy of collect.py in a separate empty directory. Existing files are skipped. Files in data/ identify project, version, archive URL and checksum, sampling counts, numeric literals and source coordinates. The one-based column is a byte offset. A numeric list can occur in unrelated code, comments or fixtures. Seven restricted call-site matches are retained for inspection. They are not the basis for the main performance estimates.
- data/excluded.txt contains 154 prior input vectors or rows excluded by the earlier ExampleLens screening. The 20 archives are not redistributed. Each upstream project retains its rights and terms. Review the archive links and upstream licences before external redistribution.
- targets.py defines exactly what is observed. search.py implements live amplification, including bounded exhaustion. study.py precomputes and replays the comparisons. In results/trials.jsonl, hits stores the first query and edit count per method and seed, or two nulls for a miss. Minimum and witness refer to the uncapped search. The original vector is preserved in the manifest. Only two edit locations are searched.
- results/manifest.csv contains the 1,480 trial assignments. results/comparison.csv gives the four attempt limits per method and stratum. metrics.py generates these files and results/metrics.json. 'optimal' measures first hits with minimum edit cost.
- regression.py generates and checks the 864 snapshot tests with the original and alternate settings. verify.py re-enumerates the finite domain independently, using the same library implementations. test_study.py checks invariants, scalar expectations, statistics, data disjointness and exact suite selection.
- upstream.py calls eligible pandas tests from the pinned pandas installation, temporarily replacing one Series default only during a test and restoring the original implementation. results/developer.json includes names, passes, errors, skips and invocation counts. This script runs trusted packaged tests only.
- suites.py checks a previously unused library and runs a dynamic program to select shared examples. Masks encode target coverage in the order of the APIs in results/transfer.json.
- legacy.py uses the bundled 1.0 inputs and summary to score a v2 adapter under the older protocol. Qwen numbers are archived v1 results. No fresh model generation or v2 LLM experiment is implied. Source data for the external v1 arm are four features from 24 rows of [Volker Lohweg, Banknote Authentication, UCI, 2012](https://doi.org/10.24432/C55P57), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with labels removed.
- related-work.md gives the targeted screening record and open questions.
