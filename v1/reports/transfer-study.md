# Teaching row and column operations with equal-sized outputs

ExampleLens · Python 3.12.10 · NumPy 2.2.6 · pandas 2.2.3

A case succeeds when at least one of four candidate matrices gives two equally shaped outputs with a different finite value at the same position. A change of length or of missing values alone earns no credit.

| Cases | Structured | Random, first seed | Random, ten-seed mean | Random range |
|---|---:|---:|---:|---:|
| NumPy pilot | 30/30 (100.0%) | 28/30 (93.3%) | 93.0% | 27–29 of 30 |
| pandas combinations | 427/432 (98.8%) | 396/432 (91.7%) | 91.8% | 394–399 of 432 |

## What the budget changes

Individual attempts at seed 7219 give a different ranking. Structured candidates cover more distinct cases, even though fewer attempts succeed overall. Attempts from the same input are related.

| Cases | Method | Successful attempts | Invalid attempts |
|---|---|---:|---:|
| NumPy pilot | structured | 81/120 (67.5%) | 1 |
| NumPy pilot | random | 89/120 (74.2%) | 1 |
| pandas combinations | structured | 1343/1728 (77.7%) | 0 |
| pandas combinations | random | 1395/1728 (80.7%) | 0 |

## pandas results by operation

| Operation | Structured | Random at seed 7219 |
|---|---:|---:|
| min | 36/36 (100.0%) | 36/36 (100.0%) |
| max | 36/36 (100.0%) | 35/36 (97.2%) |
| sum | 36/36 (100.0%) | 36/36 (100.0%) |
| prod | 36/36 (100.0%) | 36/36 (100.0%) |
| mean | 36/36 (100.0%) | 36/36 (100.0%) |
| median | 36/36 (100.0%) | 36/36 (100.0%) |
| std | 36/36 (100.0%) | 36/36 (100.0%) |
| var | 36/36 (100.0%) | 36/36 (100.0%) |
| count | 36/36 (100.0%) | 36/36 (100.0%) |
| nunique | 36/36 (100.0%) | 36/36 (100.0%) |
| any | 33/36 (91.7%) | 3/36 (8.3%) |
| all | 34/36 (94.4%) | 34/36 (94.4%) |

### Every structured miss

| Method | Original input | Source in pandas docstring |
|---|---|---|
| any | (1.0, 0.0, 0.0, 0.0) | Series.autocorr:38 |
| all | (0.0, 3.0, 4.0, 5.0) | Series.case_when:34 |
| any | (1.0, 0.0) | Series.diff:70 |
| all | (0.0, 1.0, 2.0, 3.0) | Series.dot:34 |
| any | (1.0,) | Series.item:15 |

## Scope and protocol

- From 274 one-line prompts mentioning pd.Series in the public Series method documentation, the parser accepted 75 finite numeric list or tuple literals with 1–8 elements. The 199 others are outside this experiment. After deduplication, 36 vectors were reused across 12 DataFrame operations. These are constructed tasks, not independent documentation examples.
- The NumPy set reuses all 30 one-dimensional pilot inputs. This is an exploratory reanalysis. A singleton gets a trailing zero. Both methods preserve the input as the first row of a square matrix, adding up to seven rows. Larger edits may cost readers more effort.
- Structured edits fill added rows with zeros, a positive constant, a negative constant or a stripe. Random edits sample cells from a bounded alphabet. Both add one missing value on trial four for floating inputs. We use axis 0 vs −1 in NumPy and 0 vs 1 in pandas.
- The first seed yields 393 successes in common on pandas, 34 structured-only, 3 random-only and 2 neither. Random seeds range from 7219 to 7228. This range measures seed variability, not sampling uncertainty.
- A separate scalar Python calculation checks pandas outputs. The study does not test developer comprehension, software quality or how often a documentation author intended to teach axis behavior.

## Reproduce

Install requirements-transfer.txt and run these modules in order in the project environment.

    python -m examplelens.transfer
    python -m examplelens.sensitivity
    python -m examplelens.transfer_report
    python -m unittest discover -s tests
