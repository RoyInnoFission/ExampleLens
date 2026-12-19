# Reproducing the extended evaluation

This directory contains the developer suite comparisons and historical patch screen. The parent README covers the core, Bottleneck, pandas and legacy experiments. Results in evidence are the recorded run. Make a working copy before replaying. Always check checksums in the extracted archive before running code. The Windows reference system used CPython 3.12.10 with two local environments. Paths below assume a shell in validation. Use a short path for extraction. No API key, administrator privileges, paid model or private AmPyfier binary is needed.

## Check the supplied records offline

    ..\.venv\Scripts\python.exe -B audit.py
    ..\.venv\Scripts\python.exe -B context_check.py

The first command needs only standard Python and the files in this bundle. The second needs the parent environment with extras-lock.txt. The audit validates the historical lock, test identities, control stability, detections and minimum edit costs and writes evidence/panel.csv. Read the file alongside the [experiment guide](../../EXPERIMENTS.md). The same seed is identified by each column suffix. The generated columns use ordinary Pynguin settings, typed columns the follow-up and calls columns the common input cap. Empty archived entries mean out of scope. A blank generic_calls field means no success within seed plus four edits. The capped analysis uses a maximum of four including the seed. Test durations vary by machine.

## Environment and trusted projects

After creating the parent environment per the parent README, run in PowerShell from this directory.

    ..\.venv\Scripts\python.exe -m venv .pygen
    $p = ".\.pygen\Scripts\python.exe"
    $v = "..\.venv\Scripts\python.exe"
    & $p -m pip install -r pygen.lock
    & $p -B sources.py
    Invoke-WebRequest -Uri "https://codeload.github.com/SchoofsEbert/AmPyfier_evaluation/zip/refs/heads/main" -OutFile ampyfier-public.zip

The PyPI source download checks upstream hashes. Compare .sources/*.json with the pinned records in evidence before executing tests. No setup script is required. The public evaluation archive SHA-256 at collection was f8779c862a1f0752c6a03cfef96c5eb05f6ac0ad863257fc59053a36a8f5b57f. The replay checks the two member digests before import. If the public branch changes, the evaluation is also described at https://doi.org/10.5281/zenodo.6856648. Only use matching files. TheFuzz uses SequenceMatcher without optional python-Levenshtein.

## Executing the panel

Run only reviewed code and test suites in an isolated, disposable environment. Pynguin executes the program under test. The generation script opts into that behavior only for the bundled local wrappers. Do not substitute untrusted projects. A Python virtual environment isolates dependencies and provides no security boundary.

    & $p -B suite_runner.py --all --fresh
    & $p -B am_replay.py
    & $v -B lens_panel.py
    & $p -B replay.py
    & $p -B budget.py
    & $p -B ablation.py
    & $v -B audit.py
    & $v -B -m unittest -v test_validation

The --fresh flag matters when recorded files exist. A pytest code of 1 for a changed release is expected when a test detects a change. All 30 project runs must complete. Each of the 27 defaults belongs to one project. The generated suites are replayed as a group in each of 29 new processes (two clean and 27 substitutions). The eight additional unit tests describe the supplied results. Their exact numerical checks apply to recorded runs. Evidence/ablation.json records post hoc differential detections combined by set union with Pynguin. These are analytical unions with added tests, not fresh generations.

To repeat Pynguin generation itself in a new copy, run both commands below before replay.py. Generation is time limited. Identical emitted tests are not guaranteed. Inspect new test files before execution. Python 3.12 support is experimental. The two configurations and search limit are defined in generate.py. Each record.json includes the test SHA-256 and wall time. Time budgets cover generation search only.

    & $p -B generate.py --fresh
    & $p -B generate.py --typed --fresh

## Historical screen

    & $p -B fetch.py
    & $p -B history_mine.py mine
    & $v -B historical.py
    & $v -B context_check.py

The three public SWE-bench Parquet files are downloaded only for re-mining. Check their hashes against evidence/changes.json. The original protocol hash is already present. Do not recreate it. Historical scoring can run on evidence/changes.json without downloading any patches. No historical patch is executed. The old and new literal values are identified by the diff. The selection and scoring rules preceded download, not an independent preregistration. The manual receiver audit followed scoring. Evidence/receiver-audit.json lists exclusions, metadata and additional reconstructions. Never count the three inputs for pandas-25182 as separate defects.

## What was compared

The code tests 27 selected, constructed defaults. Pynguin saw unmodified typed wrappers. The ExampleLens adapter knew the target and had access to changed executions. Archived AmPyfier tests were available only for TheFuzz in this comparison. This study uses the same target substitutions in each overlapping project and a shared output check in the input comparison. Candidate choices, search overhead, objectives and prior knowledge differ. An assertion that fails after a change demonstrates sensitivity. It does not prove a real bug or validate the original implementation.
