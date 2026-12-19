# Experiments and evidence

[Start with the demo](README.md) · [Historical evaluation](#historical-evaluation) · [Reproduction paths](#reproduction-paths)

## What counts as a result?

| Study | Unit | Criterion |
|---|---|---|
| API examples | Input and option | Changing an option makes a result observable under that experiment's comparison rule. |
| Altered defaults | One deliberate default change | A test that passed in the control fails after the change. |
| Historical evaluation | Input and commit | The input starts out correct. After editing, the parent violates an expected result or property and the fix passes. |
| Additional faults | Unique fixing commits | The edit exposes a confirmed defect missed by every starting input in that group. |

One defect can fail on many inputs. A count of failing examples can rise without adding a defect. Contrast rates cannot measure developer understanding. An API alternative can be valid in another context.

## 1. API examples and axis changes

- The [pilot](v1/pilot/) demonstrates hidden effects. The [documentation inputs](v1/data/documentation.json), [synthetic results](v1/reports/synthetic.json) and [reference checks](v1/reports/upstream.json) extend it. The documentation experiment exposed 8 of 9 hidden effects and the generated set exposed 384 of 384. The comparison is conditional on these examples.
- The [NumPy study](v1/reports/numpy-axis.json) records 197 prompts across 33 functions. Of 144 reference checks, 143 matched. The comparison retained 137 prompts after eligibility checks. Skips and the disagreement are part of the record.
- The [pandas transfer experiment](v1/reports/transfer-study.md) crosses 36 vectors with 12 operations. The two axes must return the same shape and differ at a finite position. Four structured fills solved 427/432, random seed 7219 solved 396/432 and the [Qwen trial](v1/reports/model-study.md) solved 401/432. The fourth attempt injected a missing value for all three. Repetitions consumed attempts. [Ten-seed sensitivity](v1/reports/random-seeds.json) and the [baseline audit](v1/reports/baseline-audit.md) show how the sampled values affect the comparison.
- The [holdout design](v1/holdout-plan.md) and [results](v1/reports/holdout/comparison.md) separate 48 synthetic vectors and 24 UCI rows. Both adaptive and fixed-opening methods reached 576/576 and 288/288. These totals alone give no evidence that feedback helped. Inspect [first hits](v1/reports/holdout/first-hits.csv) or download the repository and open the [interactive comparison](v1/reports/holdout/comparison.html) locally.

The [v1 instructions](v1/README.md) describe the recorded Qwen outputs, optional inference and input filtering. Model weights are external. The UCI Banknote Authentication data by Volker Lohweg are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) via [UCI](https://doi.org/10.24432/C55P57). The evaluation selects feature rows and omits labels. Python fixtures include the [CPython licence](v1/data/CPython-LICENSE.txt).

## 2. Bounded numerical edits

[Collection](v2/collect.py) extracts numbers from 20 pinned Python source archives. The [manifest](v2/results/manifest.csv) crosses 148 API–parameter pairs with ten inputs each. Source coordinates identify the literals. The original calling context may be absent. See the [protocol](v2/protocol.md), [candidate generator](v2/search.py) and [observation rules](v2/targets.py).

Of 1,480 assignments, 529 showed finite differences, 21 showed special-value differences and 10 had different output shapes before editing. The remaining 920 enter the search comparison. A candidate can change one or two designated positions. Testing cheaper edits first guarantees minimum changed-cell count for the first hit within that finite domain. It gives no guarantee about other positions or smaller numerical changes.

| Policy | Cases within four queries | Source |
|---|---:|---|
| Version 2.0 | 842 | [Primary comparison](v2/results/comparison.csv) |
| Without cost layers | 844 | [First hits and edit counts](v2/results/trials.jsonl) |
| Uniform random, mean | 793.1 | [Aggregate metrics](v2/results/metrics.json) |
| Version 3.0 | 843 | [Secondary replay](v3/numeric.csv) |

The full search could distinguish 864 cases, leaving 56 unreachable. Of the 842 early hits, 700 differed at a finite position. On the same 920 tasks, 3.0 used 1,534 queries compared with 1,220 for 2.0. Raising the cap to eight yielded 861 versus 846. The two 3.0 scheduling policies tied at eight. The [verification record](v2/results/verification.json), [regression snapshots](v2/results/snapshots.json), [timing](v2/results/times.json), [Bottleneck transfer](v2/results/transfer.json) and [pandas release checks](v2/results/history.json) document distinct follow-ups. The latter compare releases and can include unrelated changes.

## 3. Developer suites and generated tests

The [panel](v2/validation/evidence/panel.csv) covers 27 altered defaults in TheFuzz, more-itertools and natsort. Developer suites detected 13. Five type-guided Pynguin runs detected 17–21. The targeted adapter detected 27. It knew which option to exercise and could compare both executions. The initial Pynguin configuration had lower coverage. The follow-up changed several settings together. A [targeted input control](v2/validation/evidence/ablation.json) closed most of the gap.

Only the [public AmPyfier evaluation](https://doi.org/10.5281/zenodo.6856648) was used. On TheFuzz, the archived original suite detected 2 of 14 altered defaults and the amplified suite detected 4. [Replay evidence](v2/validation/evidence/ampyfier.json) covers this project alone. No private generator or fresh AmPyfier run was involved.

The [historical patch screen](v2/validation/historical-plan.md) is a separate, exploratory analysis. It extracts literal keyword substitutions from patch text. Read the [receiver audit](v2/validation/evidence/receiver-audit.json) before interpreting a match as a concrete library call.

## Historical evaluation

### Development on Python

The [Python roster](v2/validation/paired/bugs.csv) includes 15 pairs from TheAlgorithms/Python, keon/algorithms, PyDash and boltons. Fourteen reference checks reproduced. Version 2.0 reached 0/17 eligible fixed examples and 0/19 parent examples in four edits. The [development replay](v3/development.json) reached 4/17 and 6/19 for version 3.0. A static preference reached the same counts. These results informed the new design.

### Transfer to JavaScript

The [planner freeze](v3/freeze.json) covers the implementation and development results. The subsequent [design lock](v3/design-lock.json) covers the JavaScript tasks, adapters, source digests and observation procedure. These local hashes identify file versions. They do not independently establish timing. The projects were outside development and collected after the planner freeze. Task selection was purposive and the adapter design used knowledge of the fixes.

| Project | Pairs | Confirmed |
|---|---:|---:|
| simple-statistics | 7 | 6 |
| d3-array | 3 | 3 |
| Ramda | 2 | 2 |
| Underscore | 2 | 2 |
| Lodash | 1 | 1 |

The [commit table](v3/commits.csv) links every parent and fix, including the unconfirmed multiple-quantile example. [Source hashes](v3/sources.json), [expected outputs](v3/oracles.py) and the [worker](v3/worker.cjs) define the replay. Each pair ran in parent, fix, fix, parent order. The [observations](v3/observations.json) include 2,440 paired probes with duplicates retained. The [live audit](v3/recheck.json) repeated 167 probes on each side. Checks apply to selected functions in a common runtime. No independent human adjudication was performed.

| Input accounting | Fixed seeds | Parent examples |
|---|---:|---:|
| Starting cases | 45 | 33 |
| Unconfirmed target | 3 | 3 |
| Invalid | 2 | 0 |
| Already failing | 21 | 10 |
| Eligible | 19 | 20 |
| Distinct bugs with eligible inputs | 9 | 8 |
| Reachable cases in the edit domain | 13 | 8 |

One initial example overlaps between groups. Compare methods within each column. The initial check is free. Invalid proposals consume a query. A failure on the fixed revision earns no credit. The expected property can admit multiple answers. For example, any original index with the required lower-median value is acceptable.

### Which components helped?

| Method | Fixed seeds | Parent examples |
|---|---:|---:|
| Version 3.0 | 10 | 5 |
| Without feedback | 8 | 3 |
| Without diversity | 12 | 5 |
| Static preference alone | 12 | 5 |
| Version 2.0 | 12 | 5 |
| Uniform random | 7.83 | 2.43 |
| Hypothesis | 7.50 | 2.57 |
| Pynguin input replay | 6.40 | 2.40 |
| Dynamic shared budget | 10 | 5 |
| Round-robin shared budget | 12 | 5 |

The primary cap is four edits per eligible example. Shared schedules instead distribute four times the group size, with a cap of eight per example. Uniform sampling and Hypothesis use 30 streams. The indirect [Pynguin comparison](v3/pynguin_inputs.py) uses five recorded Python suites over response tables. The first four emitted integers per task index candidates modulo the domain size. Empty slots stay empty. This measures proposals under a wrapper, with no native JavaScript generation claim.

The [planner](v3/lens3.py) orders by changed-cell count, then uses feature preference, a bonus for untried features and feedback from completed queries. It sees the fixed return as feedback. The [evaluation driver](v3/evaluate.py) handles oracle decisions separately. Task adapters restricted NaN to three contexts. Version 2.0 received a missing-value rule for those tasks after inspection. Version 3.0 ranked the same candidates without the label. This asymmetry limits causal interpretation.

Both versions added the same three defects missed by all starting examples in each group. They involved NaN propagation in a minimum, mapping a median index back to the original array and respecting the starting offset of an index search. The [finite-input sensitivity check](v3/audit.json) left zero additional defects. No population-level estimate follows from these related examples.

### Trace a result

1. Find the task key and the exact revisions in [commits.csv](v3/commits.csv). The seed index is zero-based within the input group.
2. Locate that key, arm and seed in [eligible.csv](v3/eligible.csv). A method column records the attempt of first success. A blank indicates no success within its budget. The witness column records an exhaustive-search example.
3. Inspect [scores.json](v3/scores.json) for each run's task index, candidate index and status. The matching row in [observations.json](v3/observations.json) reserves slot zero for the original input. Candidate j uses slot j + 1. An absent location means an invalid proposal.
4. Compare [methods.csv](v3/methods.csv) with [audit.json](v3/audit.json) and [proposals.json](v3/proposals.json). Hits count examples, bugs count distinct fixes reached, additional excludes every fix already exposed in that group, and queries counts charged proposals. Random rows are means.

## Reproduction paths

| Goal | Instructions |
|---|---|
| Verify repository files and replay recorded data | [Root commands](README.md#verify-the-release) |
| Rebuild axis reports or rescore saved model outputs | [Version 1](v1/README.md) |
| Reproduce numerical trials, timing or pandas checks | [Version 2](v2/README.md) |
| Recreate tool comparisons or run additional suites | [Validation environment](v2/validation/README.md) |
| Download the earlier Python pairs | [Python historical instructions](v2/validation/paired/README.md) |
| Execute both JavaScript revisions and recheck witnesses | [Version 3](v3/README.md) |

Use isolated environments for third-party code. The offline verification path does not download historical sources or run generated Pynguin tests. Treat original locks as read-only. Timing, stochastic generation and dependencies may vary across platforms. Keep the recorded outputs alongside a fresh replay for comparison.

