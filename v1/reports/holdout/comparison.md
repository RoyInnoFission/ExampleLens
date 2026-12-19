# ExampleLens | Held-out pandas axis comparison

A success means that the two axis settings give at least one different finite value with identical output shapes. Every matrix serves all twelve operations. The experiment tests example generation. It does not measure classification accuracy or comprehension.

## Fresh synthetic inputs

48 vectors, 576 related operation cases. Counts are cumulative. Random rows give ten-seed means. Full inputs have all twelve successes.

| Method | 1 try | 2 tries | 3 tries | 4 tries | Final rate | Full inputs | Seed range |
|---|---:|---:|---:|---:|---:|---:|---:|
| Adaptive | 526 | 528 | 528 | 576 | 100.00% | 48/48 | Fixed |
| Same start, no feedback | 526 | 528 | 528 | 576 | 100.00% | 48/48 | Fixed |
| Structured | 451 | 522 | 522 | 570 | 98.96% | 42/48 | Fixed |
| Random, variable zero rate | 440.3 | 465.2 | 499.8 | 569.2 | 98.82% | 42.3/48 | 566 to 573 |
| Random, 50% zeros | 449.7 | 477.6 | 488.7 | 549.6 | 95.42% | 27.1/48 | 542 to 555 |
| Random, 20% zeros | 444.4 | 464 | 470.8 | 527.4 | 91.56% | 4.9/48 | 525 to 530 |
| Qwen 0.5B | 451 | 462 | 463 | 524 | 90.97% | 29/48 | Fixed |
| Repeat once | 348 | - | - | - | 60.42% | 0/48 | Fixed |
| Zero once | 451 | - | - | - | 78.30% | 0/48 | Fixed |

Adaptive minus variable-density random at four attempts was **+1.18 percentage points**. The descriptive 95% paired bootstrap interval was +0.64 to +1.79 points.

Feedback changed the proposed fills on 2 of 48 inputs. The first successful attempt differed from the no-feedback version on 0 of 576 cases.

### Final successes by operation out of 48

| Operation | Adaptive | No feedback | Rules | Variable | 50% | 20% | Qwen | Repeat | Zero |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| min | 48 | 48 | 48 | 47.8 | 47.6 | 47.7 | 42 | 36 | 38 |
| max | 48 | 48 | 48 | 47.2 | 47.4 | 47.6 | 43 | 36 | 39 |
| sum | 48 | 48 | 48 | 47.9 | 47.8 | 48 | 46 | 36 | 44 |
| prod | 48 | 48 | 48 | 47.9 | 45.2 | 48 | 40 | 36 | 36 |
| mean | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 36 | 44 |
| median | 48 | 48 | 48 | 48 | 48 | 48 | 42 | 36 | 38 |
| std | 48 | 48 | 48 | 47.9 | 47.8 | 48 | 48 | 36 | 44 |
| var | 48 | 48 | 48 | 47.9 | 47.8 | 48 | 48 | 36 | 44 |
| count | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 0 | 0 |
| nunique | 48 | 48 | 48 | 48 | 48 | 48 | 46 | 36 | 44 |
| any | 48 | 48 | 44 | 46.4 | 30.9 | 6.4 | 40 | 12 | 44 |
| all | 48 | 48 | 46 | 44.2 | 43.1 | 41.7 | 33 | 12 | 36 |
| Without count (of 528) | 528 | 528 | 522 | 521.2 | 501.6 | 479.4 | 476 | 348 | 451 |

## UCI banknote measurements

24 vectors, 288 related operation cases. Counts are cumulative. Random rows give ten-seed means. Full inputs have all twelve successes.

| Method | 1 try | 2 tries | 3 tries | 4 tries | Final rate | Full inputs | Seed range |
|---|---:|---:|---:|---:|---:|---:|---:|
| Adaptive | 264 | 264 | 264 | 288 | 100.00% | 24/24 | Fixed |
| Same start, no feedback | 264 | 264 | 264 | 288 | 100.00% | 24/24 | Fixed |
| Structured | 264 | 264 | 264 | 288 | 100.00% | 24/24 | Fixed |
| Random, variable zero rate | 230 | 239 | 254.1 | 287.6 | 99.86% | 23.6/24 | 287 to 288 |
| Random, 50% zeros | 241.2 | 246.5 | 249.2 | 276.4 | 95.97% | 12.4/24 | 271 to 281 |
| Random, 20% zeros | 235.9 | 239.5 | 240.2 | 264.9 | 91.98% | 0.9/24 | 264 to 266 |
| Qwen 0.5B | 257 | 257 | 257 | 284 | 98.61% | 20/24 | Fixed |
| Repeat once | 216 | - | - | - | 75.00% | 0/24 | Fixed |
| Zero once | 264 | - | - | - | 91.67% | 0/24 | Fixed |

Adaptive minus variable-density random at four attempts was **+0.14 percentage points**. The descriptive 95% paired bootstrap interval was +0.03 to +0.28 points.

Feedback changed the proposed fills on 0 of 24 inputs. The first successful attempt differed from the no-feedback version on 0 of 288 cases.

### Final successes by operation out of 24

| Operation | Adaptive | No feedback | Rules | Variable | 50% | 20% | Qwen | Repeat | Zero |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| min | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| max | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| sum | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| prod | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| mean | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| median | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| std | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| var | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| count | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 0 | 0 |
| nunique | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 24 |
| any | 24 | 24 | 24 | 23.6 | 12.4 | 0.9 | 20 | 0 | 24 |
| all | 24 | 24 | 24 | 24 | 24 | 24 | 24 | 0 | 24 |
| Without count (of 264) | 264 | 264 | 264 | 263.6 | 252.4 | 240.9 | 260 | 216 | 264 |

## What did feedback add?

The same opening edit followed by fixed fills matched adaptive search on every case at every budget. The data support the value of the opening edit. They provide no evidence that the extra feedback logic improved coverage.

## What the opening edit does

For three or more entries the second row is a constant above every original value and the remaining rows are zero. The high row has zero variance and one distinct value, while its corresponding column contains both a high value and zero. The zero row makes any false while its column contains a nonzero value. For two entries the new row flips the truth of the two original entries in reverse order. Later edits can target any remaining minimum, maximum or other failure. The ablation keeps the same opening and uses fixed positive and negative rows at attempts two and three.

The fixed second edit explains why feedback can be redundant here. For a two-entry input [a, b] it appends [s, s] where s exceeds both absolute values. The new row has minimum s, while the second column has minimum b. The first column has maximum s, while the first row has maximum below s. This single edit already covers both extrema.

For all four-attempt methods, the shared missing value guarantees a count contrast on attempt four. With no missing values, the first three attempts can solve at most 11 of 12 operations. Repeat and zero are one-shot controls. Their reported rate is for one try.

## Validation and scope

The locked scorer used pandas 2.2.3 with Python scalar references. Independent NumPy reconstruction verified 119,232 matrix-operation comparisons. Floating comparisons use rtol 1e-7 and atol 1e-10. The budget limits proposals, not runtime or feedback access. Random seeds 7219 through 7228 use paired streams. One local Qwen2.5-Coder 0.5B Instruct Q4_K_M run generated 72 constrained responses in 632.9 seconds of recorded inference.

The primary contrast uses the fresh synthetic set and the variable-density baseline. Intervals resample whole vectors 10,000 times after averaging seeds. They describe input variability conditional on these seeds. Each vector contributes twelve related cases. All inputs were selected after a local code lock. This is a local audit trail without independent time certification. The pandas operations were known during development. Prior exposure of Qwen to the public dataset is unknown.

The external sample contains 24 shuffled rows with class labels omitted from [Lohweg, V. (2012), Banknote Authentication, UCI Machine Learning Repository](https://doi.org/10.24432/C55P57), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The replay archive includes the original UCI zip, selection seed and selected row numbers.

Protocol SHA-256 `69937ee7fc4ffe20896ffd207bdb5831aa2593fdde79d16611add050ae8d481d`
