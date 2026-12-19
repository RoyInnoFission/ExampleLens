# Paired historical study on Python projects

The target for the search comparison is a passing input whose edit exposes a failure on an actual first parent and satisfies the expected result on its fixing commit. The 14 reference reproductions are a check of known behaviour. They are not discoveries by the planner.

## Reproduction

Use a clean checkout with a short local path. The parent environment described in the top-level README uses Python 3.12.10 and extras-lock.txt. A second environment described in validation/README.md supplies typing-extensions 4.16.0. For only this study, it suffices to install that package in a clean Python 3.12 environment at validation/.pygen. In PowerShell start in validation/paired.

    $main = "..\..\.venv\Scripts\python.exe"
    $isolated = "..\.pygen\Scripts\python.exe"
    & $main -B audit_pairs.py
    & $main -B -m unittest -v test_pairs

The above checks run offline. For an execution replay use the commands below. Use a disposable environment for third-party software. Python isolation mode limits import paths and does not provide an OS sandbox.

    & $main -B download.py
    & $main -B examples.py
    & $main -B paired.py
    & $isolated -I -B regressions.py
    & $main -B audit_pairs.py
    & $main -B -m unittest -v test_pairs

The downloader checks the 30 source snapshots against sources.json. The source files stay under .sources and are excluded from the archive. Only the selected modules and PyDash package sources are needed. No project install hooks or upstream test suites run. examples.py reads parent test files as text. paired.py automatically checks exact agreement with the recorded paired-results.json. The data include 2,039 paired observations per pass including the reference examples, seeds, and valid proposals for both eligible and ineligible tasks. Each revision was executed twice per pass of the script, in parent, fix, fix, parent order. The two repeated outcomes are compared before retaining one copy. regressions.py uses a second set of direct assertions in fresh processes. It checks the 15 reference cases, 11 first witnesses, and the radix regression in both revisions.

Keep all existing locks. Do not use --lock to recreate a historical record. Byte hashes require unchanged file contents. If using another executable for the target workers, set the environment variable PAIR_PYTHON to its absolute path. The planner continues to run under the main interpreter.

## Interpreting the evidence

- protocol.md and freeze.json describe the pre-retrieval freeze. design.md and design-lock.json add the pre-execution adapter freeze. These are local records with no independently timestamped preregistration. The roster was purposive. The reviewer who selected the tasks saw the patch information. Labels have no independent human adjudication.
- bugs.csv links every parent and fix, with the reference input, expected behaviour source and actual observations. The 15 records represent distinct commits. The wiggle-sort result passed on both sides and remains unconfirmed.
- examples.json contains pre-fix literal provenance including paths and line numbers. The earlier input vectors are reused under fixed call contexts. Tests involving variable names and computed expressions are outside this extractor. Four vectors overlap with the fixed arm on the same targets. The two arms must not be pooled as independent observations.
- seeds.csv lists every seed and each ranking’s first hit. Empty first-hit fields for eligible seeds indicate no witness in the allowed domain. The first-hit columns include hits beyond the four-query endpoint. Values in parent and fixed refer to the first exhaustive ExampleLens witness.
- paired.csv breaks down the four-edit endpoint by case. The new_bug field only credits a bug missed by every starting example for that target within the same arm. totals.json gives arm counts, additional distinct bugs by policy, the random expectation and descriptive budget sensitivity. An eligible input can belong to a bug also exposed by another initial input.
- paired-results.json stores one observations array per fix. Each row points to its own observations through loc, with the unedited seed first. A null location denotes a violated input precondition. Candidate order indexes exclude the unedited input. An invalid proposal consumes an attempt. The execution limit of 100,000 trace events per call was never reached.
- The three failed fixed observations all involved radix sort with a maximum value of one. One is the baseline [0, 1, 0, 1]. They are not credited as historical detections. A missing or unexpected output is never credited unless the fixing version passes the independent expectation.
- The four-query result is zero new exposures in both arms. Increasing the budget or changing the ranking after reviewing this data would be exploratory. The purpose of the frozen experiment is to keep this negative result auditable.
