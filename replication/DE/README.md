# ExampleLens 11.1 · External transfer and context checks

This supplement is independent of the large numerical replication package. Its only dependencies for offline checks are Python 3.12.10 and NumPy 2.2.6. The ZIP includes the exact earlier selection modules it imports. No target libraries, fixed versions or online lookups are required for the default commands.

From the extracted directory, run

    python -B v11/transfer_text/verify_text.py
    python -B v11/transfer_text/portable.py v11/transfer_text/portable-demo.json

Seven tests check the recorded releases, the output partitions, disjointness, corroborated transitions, the India flag regression, the generic interface and the lock files. An independent pass recomputes the guarded counts. The verifier then regenerates the forecasts using the stored host responses and checks the output tables byte for byte. Keep the line endings and do not run Python with -O.

## Adapting to a different library

Use portable.py with a JSON object containing pool (16 calibration inputs), tests (1 to 2,048 different inputs) and rules. Each rule maps its name to canonical output strings for the calibration inputs followed by the tests. Supply 1 to 48 candidate rules, independently of the library under test. Never include a patched target or expected test labels as candidates.

On the first pass omit answers. The planner lists eight zero-based indices. Add answers as a JSON object mapping each requested index to a trusted, canonical string. In Python the portable(data, ask) callback reads only the eight selected labels. Use compatible, an optional Boolean per test, to block predictions when a target and reference use incompatible conventions. Null results distinguish no compatible rule, disagreement and an explicit compatibility veto. The protected count refers to rule-by-input cells before the veto. The demonstration shows two Unicode characters joined as a flag after a newline and a different input on which the check abstains. Demo flags are illustrative.

The one-error guarantee assumes the intended behaviour is represented on every input. A direct external implementation may be much stronger than the rest of a dictionary. Removing the ICU candidate led to complete abstention in this study. The new interface does not automatically discover a suitable rule family for arbitrary software.

## Reproducing a real regression

flag_regression.py only requires a locally installed graphemeu release for its unittest entry point. It also accepts an arbitrary Python splitter through check_split. A passing splitter should group the two India flag regional indicators after a newline. In isolated local copies of the official wheels, the test failed for 0.7.1, passed for 0.7.2 and 0.8.1 and failed for 0.10.0. The larger diagnostic flag.csv also checks 0.11.0 separately from the primary edition-matched results. This recurrence is not counted as a newly confirmed repair.

## Reading the results

- protocol.md and forward.md describe the two stages. D had 91 entries, 48 initial successes and five further releases recovered using QuickJS-NG. E had 13 further entries, 11 executed. flow.csv preserves every exclusion. The final denominator is 64 releases, seven distribution names and five grouped lineages. npm grapheme-splitter and graphemer form one group. Python grapheme and graphemeu form another. Family labels describe this grouping only.
- summary.csv has one row per scope, subset and method. Choose all or one subgroup. Never add the all rows to their components. Details appear in details.csv. An output is a list of lengths in code points. The algorithm receives strings and calibration answers only. The host reference engine uses Unicode 17.0. Word boundaries, locale tailoring and arbitrary production configurations are out of scope.
- The standard input group is the deduplicated official suite for each release. Wrapped tests place each string between hard boundaries. Emoji are fully qualified sequences from Emoji 15.1. Message inputs add short text and newlines. Extend is an exploratory diagnostic with an additional combining mark before each joiner. There is one expected cluster per isolated fully qualified or edited emoji. These examples are synthetic. Several share the same underlying cause. context.csv gives the independent consistency test on related pairs without consulting a reference answer.
- guard defers on potential version mismatch. It was developed after D. In E it made 118,518 predictions on 118,534 observations. It preserved the 260 detections and removed eight false alerts. All positive E cases come from one release. In D and E combined, 17,180 of 17,196 standard-relative failures were detected, with 3,196 deferred answers. The same strong reference engine underlies the raw and guarded policies. These figures cannot be interpreted as a general accuracy estimate.
- changes.csv reports changes on both sides of adjacent, same-edition transitions. evidence.json gives upstream sources for five grouped repairs and one separately identified missing-rule implementation. Patch links are public. None of the thousands of repeated observations provides an additional independent fix. Regressions in 0.3.0 must be retained alongside its positive outcomes.
- stress.csv exhausts the single-label neighbourhood using one representative of unseen answer strings. E is new at the release level. Some source projects were familiar. The four pyuegc releases had no failing cases. There is no externally timestamped preregistration or external human adjudication.

## Provenance and optional fresh replay

editions.csv identifies the official Unicode files, plus exclusions and hashes. properties.json identifies the second-stage character data. UNICODE-LICENSE.txt applies to the Unicode data and derived test files. Inputs and predictions are compressed JSON with the same input order, followed by the corresponding wrapped cases. In forward-traces.gz the rows for supported editions append the emoji, message and edited cases in that order. Nonempty reverse_delta entries would be excluded. Original trace records in traces.gz preserve the first engine. The original ICU responses and the new emoji responses are stored separately. A full offline rescore never executes untrusted archive code.

For a fresh online replay, use an isolated disposable environment with no personal files or credentials. Keep archives separate from the extracted package. The two JavaScript engines use distinct directories and cannot be imported together. Original versions were Node 24.24.0, ICU 78.3, QuickJS 1.19.4 and quickjs-ng 0.18.0.2. Python workers import selected pure source files from the historical distributions. Inspect any new dependencies before execution. These are the original stages, with the package root as the working directory.

    python -B v11/transfer_text/get_data.py scratch meta
    python -B v11/transfer_text/get_data.py scratch files
    python -B v11/transfer_text/plan.py scratch
    python -m pip install --target scratch/engine --no-cache-dir --no-deps --only-binary=:all: quickjs==1.19.4
    python -B v11/transfer_text/replay.py scratch
    python -B v11/transfer_text/extra_data.py scratch
    python -B v11/transfer_text/guard.py scratch
    python -m pip install --target scratch/engine2 --no-cache-dir --no-deps --only-binary=:all: quickjs-ng==0.18.0.2
    python -B v11/transfer_text/forward.py scratch
    python -B v11/transfer_text/flag_probe.py scratch
    python -B v11/transfer_text/score.py

Public metadata may change. The online procedure is documented from the collection runs and has not been repeated end to end from the ZIP. The local functions reject changed reference outputs. Preserve the locked evidence, compare new observations in a separate workspace and discard only this study's disposable scratch directory after validation. No archive is included in the distribution.
