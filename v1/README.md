# ExampleLens

Inspect which API options produce observable differences on a supplied input. The pilot uses only Python's standard library. Verified on Windows with CPython 3.12.10.

## Run from the project root in a terminal

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m examplelens
.\.venv\Scripts\python.exe -m examplelens --compare "textwrap.wrap('tea', width=6)" break_long_words
.\.venv\Scripts\python.exe -m examplelens --scan README.md
```

Open `reports/review.html` locally. Filter and expand rows to review actual return values. The JSON files in the same directory are regenerated on every study run. Keep copies for archival experiments.

## Locked comparison on new inputs

Open reports/holdout/comparison.html for the results. See holdout-plan.md for the
prospective evaluation design. The replay archive preserves byte-for-byte hashes of
the locked files. Extract it as-is with original line endings. The checks use the
saved Qwen responses and the included UCI source archive. No model or network
access is required after installing the study dependencies. Use Python 3.12.10
with a fresh virtual environment.

    python -m pip install -r requirements-transfer.txt
    python -m examplelens.holdout_data verify
    python -m examplelens.holdout controls
    python -m examplelens.holdout qwen
    python -m examplelens.holdout_verify
    python -m examplelens.holdout_report
    python -m unittest discover -s tests -v

The controls and qwen commands recompute every result and reject changed scores.
The independent verifier reconstructs the raw matrices and uses NumPy. The report
command also runs the verifier. The first-hits CSV records the first successful
attempt per operation, with blank cells for unresolved contrasts. One row represents
one input, method and seed. Fixed methods have one trial series per input.

The local lock was created with python -m examplelens.holdout_data lock before
drawing a new seed with the draw action. The assemble action selects the frozen
samples from the seed and the UCI archive. These actions use exclusive creation.
Do not repeat them for a replay. The dataset() function checks the saved selection
by reconstructing both sets. The protocol and dataset hashes provide a local audit
trail. They do not certify when an independent party first saw the data.

For optional fresh model inference use a separate copy of the bundle. Install
requirements-model.txt and run python -m examplelens.model_trial --download to
verify the specified weights. In that copy, archive qwen.json and model-scores.json
outside reports/holdout before running python -m examplelens.holdout infer and
python -m examplelens.holdout qwen. Model sampling and runtime can vary across
machines. Original generation ran the first 48 prompts and resumed for the last 24.

The bundled UCI archive is [Banknote Authentication](https://doi.org/10.24432/C55P57)
by Volker Lohweg (2012), UCI Machine Learning Repository,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The evaluation uses
four features from 24 sampled rows and omits the class labels.

## Pandas baseline sensitivity

See [the baseline audit](reports/baseline-audit.md) for the comparison of three random
sampling schedules, structured edits and cached Qwen responses. These are exploratory
results on the same 36 inputs. Each attempt supplies one matrix shared by 12 operations.
The replay archive includes the cached responses and control data. From the project
directory with Python 3.12.10, run the following commands.

    python -m pip install -r requirements-transfer.txt
    python -m examplelens.model_report
    python -m examplelens.baseline_audit
    python -m unittest discover -s tests

To regenerate the original control data first, run examplelens.transfer and then
examplelens.sensitivity with python -m. The audit checks all ten original seeds and
stores first successful attempts by case in reports/baseline-audit.json.

## Scanner fixtures

The scanner reads single-line Python fences and doctest prompts. It parses syntax without executing the source. Supply a target separately to compare a call. Option presence alone does not establish author intent.

```python
json.dumps({'a': 1, 'b': 2}, sort_keys=True)
textwrap.wrap('tea', width=6, break_long_words=True)
```

## Reproducible pilot

- The 30 manually selected examples in `data/documentation.json` reference the [CPython 3.12.10 documentation](https://github.com/python/cpython/tree/v3.12.10/Doc/library) by file, line and Git blob. Three pretty-printer examples use equivalent literal inputs with pformat. One CSV loop is reduced to a reader call. Adaptations are marked. Targets and expected visibility are provisional judgments assigned for this pilot before scoring. Some targets probe defaults unrelated to the documented purpose.
- The seven synthetic families use known input properties as reference labels. For instance comma count predicts whether splitting once differs from unlimited splitting. The 700 examples share generation rules. The 175 fresh-seed test inputs check repeatability within the same families. They are not an independent sample of real documentation.
- Each comparison changes one specified option and repeats both calls. A difference in Python return values counts as visible. For JSON this includes character escaping and ordering in the serialized text. For CSV the reader is materialized as rows. The first successful typed edit is recorded. Unsuccessful searches stay in the denominator.
- The separate `select_examples` function in `examplelens/study.py` solves a small maximum-coverage problem exactly. It retains the original call and chooses up to three other inputs to distinguish as many Boolean configuration pairs as possible. See `test_grid` for a working example.
- Detection agreement, edit success and comprehension are distinct. The original documentation observations had 21 visible and nine hidden effects. Edits revealed eight of nine. For re-1020, case changes did not distinguish case-insensitive matching for the word/digit pattern. No claim of developer benefit follows from these results.

## Limits and next study

The parser supports a restricted list of functions, keywords and patterns. Use locally reviewed small examples only. It is not a sandbox for general code. There is no automatic inference of author intent, trained model or user study in this pilot. Before estimating prevalence, define a sampling frame, freeze targets with independent annotations, hold out libraries, and evaluate transfer to new inputs with developers.

Documentation examples are drawn from Python Software Foundation materials. See [Python documentation licensing and history](https://docs.python.org/3.12/license.html) for attribution and licensing terms.

## Additional checks

### Local Qwen comparison

This optional experiment requires the completed pandas transfer and sensitivity runs.
If you have the saved reports/qwen-candidates.json, replay without installing a model.

    python -m examplelens.model_report
    python -m examplelens.model_view

Open reports/model-view.html for individual proposals and reports/model-study.md
for paired results. The JSON records include all cases, including misses.

To regenerate with the verified local CPU model in an activated Windows Python
3.12 virtual environment, first archive previous results in a different folder.
The generation command resumes an existing matching checkpoint. The model file
is stored in the virtual environment and must match the pinned SHA-256.

    python -m pip install --only-binary=:all: -r requirements-model.txt
    python -m examplelens.model_trial --download
    python -m examplelens.model_trial
    python -m examplelens.model_report
    python -m examplelens.model_view

The model selects digits under a fixed grammar. No generated code runs.
Four matrices are shared across the 12 operations for each vector. Use the
recorded candidates for exact replay. Independent inference can vary by hardware.
The CPU wheel pin is for the tested Windows environment.


### Interactive case explorer

After the two transfer runs below, run `python -m examplelens.explorer` to build
`reports/explorer.html`. Open it in a browser. No web server or internet connection
is needed. If the first-hits file is missing, rerun `python -m examplelens.sensitivity`.
The chart compares success within the first 1–4 attempts in the original order.
The random mean uses all ten seeds. The case filter and matrices use seed 7219 only.
The 36 pandas vectors recur across all 12 operations. These are case counts, not
independent observations or a measurement of learning.

### Same-shape transfer experiment

Use the project virtual environment. Run these commands in order.

    python -m pip install -r requirements-transfer.txt
    python -m examplelens.transfer
    python -m examplelens.sensitivity
    python -m examplelens.transfer_report
    python -m unittest discover -s tests

Open reports/transfer-study.md for the protocol and results. reports/axis-transfer.json
contains every attempted matrix at seed 7219. reports/random-seeds.json contains
the repeated random controls. This experiment is separate from the earlier one-row
comparison. It changes the edit budget and uses a stricter success criterion.

### NumPy axis experiment

Install the optional dependency using `python -m pip install -r requirements-study.txt`.
Run `python -m examplelens.numpy_study` to generate `reports/numpy-axis.html` and
`reports/numpy-axis.json`. No network access is needed during the study. 

The sample comprises parseable docstring prompts calling their own named function
as np.function across the 33 functions listed in examplelens/numpy_study.py.
Setup uses a limited numeric AST interpreter. We compare original results to
published numeric examples (shape and values, ignoring dtype, matching NaNs,
relative tolerance 1e-7 and absolute tolerance 1e-10 for floating point).
Do not interpret replay agreement as the fraction of all prompts supported.
The axis contrast compares 0 to -1 regardless of the example's original teaching goal.
The first distinction recorded is element count, then flattened values, then shape.
Runtime warnings on edits count as unsuccessful. We retain all skipped rows.

For hidden 1D cases compare two edits with equal cost. Each stacks the input above
one additional row, either another copy or zeros of the same dtype. Both change rank,
so an observed contrast may reflect the new dimensions alone. These are exploratory
comparisons within one version of one library. The pilot was developed while examining
this corpus and is not a blind evaluation. Paired results are descriptive, not an
estimate of learner benefit. Data source: NumPy 2.2.6 docstrings distributed with the
installed package, copyright NumPy Developers, see the package license.

### CPython query and regex checks

Run `python -m examplelens.validate` in the activated environment. This writes `reports/upstream.json` separately from the original study. The pinned [CPython URL parsing tests](https://github.com/python/cpython/blob/v3.12.10/Lib/test/test_urlparse.py#L14-L176) provide reference outputs with blank values retained. We derive the opposite setting by dropping empty values. The fixtures are extracted as data, with source line numbers and the original blob ID. See data/CPython-LICENSE.txt for terms.

The two functions share inputs. There are 79 calls on 40 distinct typed inputs. Matching 158 expected outputs is a compatibility check on the same Python release. It cannot estimate accuracy on unseen libraries or developer comprehension. Separately, for hidden cases we verify that the extra blank field is observable and all earlier fields survive.

For re-1020, the expression consists of word characters, a literal equals sign and decimal digits. The validation command exhaustively compares membership under each flag setting for these three atoms on Python strings. Neither capture groups nor repetition introduce case comparisons. This diagnostic is specific to that expression. Keep the observed pilot result at 8/9. A future study should distinguish an inapplicable option from a failed search before scoring examples.
