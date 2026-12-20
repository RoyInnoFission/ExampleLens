# ExampleLens 11 · local oracle tool

Use a separate environment with Python 3.12.10. The lightweight examples need NumPy 2.2.6 and pandas 2.2.3. No network or library builds are accessed by the tool.

    python -m pip install numpy==2.2.6 pandas==2.2.3
    python -B oracle11.py round-demo.json
    python -B oracle11.py calendar.json
    python -B oracle11.py statistic.json

The JSON contains 16 distinct examples with inputs and scalar answers, plus 1–1,024 disjoint candidate inputs. The tool computes its plan before reading any labels, queries only eight answers and emits strings for normalized values. Use the Python function oracle11.propose(domain, pool, tests, ask) to supply only those requested answers. The callback ask(index) returns a trusted label at a zero-based index. Do not derive labels from the build being tested.

- date uses [year, month, day, signed offset]. Supply integers, e.g. YYYYMMDD for a shifted date or a field value. Use valid Gregorian dates whose arithmetic results remain representable.
- stats uses five integers and a finite numerical answer. The examples use the same normalized precision as the study.
- round uses [integer coefficient, decimal scale, requested digits]. For [12349,4,2], the input is 1.2349 and an expected 1.23 is encoded as 123. All monetary answers are integers in units of the last retained digit.
- A null value means abstention. The rounding demo returns 123, 102, -1008 and null. Compare each non-null expected value with the actual test output, then check the specification before filing a defect.

## Exploratory rounding planner

    python -B round_tool.py rounding-request.json

Save the JSON plan, fill each null answer with an integer from an independent specification, and run round_tool.py on that completed file. Leave the example order and test set unchanged. The generator supports budgets 3–18, default 12. It compresses 1,200 candidate questions by their equality partitions and uses greedy selection followed by single substitutions. This heuristic has no global optimality claim. The paper's specific plan uses all 815 test inputs. A smaller request may select different questions.

The guarantee requires a represented rule over the entire batch and at most one wrong queried label. Unmodelled exceptions can evade this check. These tools predict expected values for a limited set of numeric, calendar and rounding operations. They do not establish the correctness of arbitrary programs.

## Private replication bundle

Read STATUS.md before using the original plans. The exact optimizer was locked only for C. Historical defect counts must be separated from API disagreements. The package includes the three earlier method modules in sibling directories so the original manifest paths remain valid. From the extracted root with the above Python environment, run

    python -B v11/verify_release.py
    python -B v11/verify_release.py --full

The first command checks checksums, all nine local locks, 18 tests, the 46-task forecast and all release identities. Full mode independently verifies the four optimization tables across every selection, replays stored trace scoring, regenerates fixed-schedule stress checks and evaluates the exploratory planner. It can take several minutes. It uses the original stored forecasts and public-record decisions. Existing outputs are compared byte for byte and the scripts refuse to overwrite differing files. Extract a clean copy if checks fail. Keep original line endings. The checksums record consistency and do not constitute a timestamp or evidence of independent replication.

### Result guide

1. Release flow and availability are in versions.csv, transfer-releases.json, money-flow.csv, final-summary.csv and the three availability/support files. Stable observations are compressed JSON. Each forward result has a list or map of reverse-order differences to exclude.
2. The four *optimal.json or *optimum.json files report exact objectives. The first bank has separate date and statistics panels. Use audit_final.py --optima for an independent calculation.
3. guarantee.csv and money-stress.csv report exhaustive single-label substitutions. The method el11 denotes radius-one consensus at the listed policy in these tables. Source A has a separate, earlier +1 stress exercise. The stress tables hold clean adaptive schedules fixed.
4. raw-metrics.csv uses el11 for adaptive A. transfer-metrics.csv uses el11 for the original pair design B. money-raw.csv uses protected for exact C. Use final-summary.csv for exact results across A, B and C. The bank codes old, transfer and money mean A, B and C. Wrong means disagreement with the arithmetic reference, hit means a correct expectation on a disagreement, bad a misleading alert and false an alert on a correct output. Do not sum package rows and the all row together.
5. review.json and witnesses.csv retain the original A evidence. Study C uses money-changes.json, money-groups.json and issue133.json. The issue example was separately checked after the main replay. repair-stress.csv reports the intersection of correctly detected inputs for each known operation under every single label error. extension-audit.csv uses one more selected input and then all 16. Study A counts operation and input indices separately for each fix.
6. synth11.py generates eight- and nine-question designs. synthesis_eval.py extends the cell objective to 12, 16 and 18 labels. synthesis-stress.csv and synthesis-expanded.json are post hoc. Repeated signatures on a selected subset retain their original full-grid weights.
7. outside.csv includes a deliberately unrepresented exception. The 187 wrong clean predictions illustrate why the method cannot certify unconstrained software.

### Optional reconstruction from archived npm packages

These steps are unnecessary for offline verification. Use an isolated disposable environment for untrusted archived code. No dependency installation from the target packages is required. Additional original versions were quickjs 1.19.4, scipy 1.15.3, scikit-learn 1.6.1 and rank-bm25 0.2.2. Retain the supplied manifests, roster, evidence and forecasts. Work in an extracted copy from the parent of v11. Run each named Python script as python -B v11/NAME.py, supplying the listed arguments. Keep the v8, v9 and v10 siblings in place.

- A runs collect, bank11, reference11 pool, freeze11, forecast11, reference11 challenge, runtime11, run11, analyze11 and confirmed11. Use a fresh working directory with no runs-* cache to force target execution.
- B runs transfer_collect, extension, plan_transfer, extension score, transfer11, robustness and rescore.
- C runs decimal_collect, decimal_plan, decimal_run, decimal_analysis and verify_round. Archive SHA values and published integrity fields protect exact source identity. If artifacts are unavailable or hashes change, report them and use stored observations for comparison.
- Run protected before rescore to regenerate the retrospective plans if needed. Retain the local snapshots before any optional rerun. Archive availability, JS binding builds, timings and compression library differences can affect reconstruction. This fresh online procedure has not been re-tested from the distribution archive.
- After each study verify the stored observations and then release only your disposable archive cache and runs directory. Never remove your original records. The distributed verifier operates without downloads and ignores package installation scripts.

The manuscript and author information are intentionally excluded.
