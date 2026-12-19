# ExampleLens | How the random baseline changes the result

With four tries, structured fills solved **427/432** cases. Varying the probability of a zero across tries solved **428.9/432** on average. Across 10 seeds, it beat structured fills on 9 and tied on 1.

Excluding the **any** operation leaves 396 cases. Structured fills solved 394. The original random method averaged 394. The aggregate tie can conceal differences on individual operations.

The best observed method also depends on the attempt limit. Qwen led on the first try, structured fills led after two and three tries, and the varying zero schedule led after four. A fresh set of inputs is needed to test whether this pattern repeats.

These are exploratory comparisons on the same documentation inputs. We chose the new baselines after seeing the original results.

## Four attempts

| Method | Solved | Success | Range across seeds |
|---|---:|---:|---:|
| Structured | 427 | 98.84% | Fixed run |
| Random 20% | 396.7 | 91.83% | 394 to 399 |
| Random 50% | 413.5 | 95.72% | 410 to 418 |
| Random 10/30/70/90% | 428.9 | 99.28% | 427 to 431 |
| Qwen 0.5B | 401 | 92.82% | Fixed run |

Random results average seeds 7219 through 7228. Qwen uses one saved generation run with constrained decoding. All methods share a candidate limit. Generation costs differ.

## Cumulative successes by attempt limit

| Group | Cases | Structured | Random 20% | Random 50% | Random 10/30/70/90% | Qwen 0.5B |
|---|---:|---:|---:|---:|---:|---:|
| 1 try | 432 | 339 | 344.9 | 333.2 | 341.9 | 363 |
| 2 tries | 432 | 391 | 354.7 | 356.3 | 356.3 | 363 |
| 3 tries | 432 | 391 | 358.6 | 367.9 | 379.1 | 363 |
| 4 tries | 432 | 427 | 396.7 | 413.5 | 428.9 | 401 |

## Removing operations from the score

| Group | Cases | Structured | Random 20% | Random 50% | Random 10/30/70/90% | Qwen 0.5B |
|---|---:|---:|---:|---:|---:|---:|
| All operations | 432 | 427 | 396.7 | 413.5 | 428.9 | 401 |
| Excluding any | 396 | 394 | 394 | 392.1 | 395 | 367 |
| Excluding any and all | 360 | 360 | 359.5 | 357.2 | 359.4 | 341 |
| Excluding any, all and count | 324 | 324 | 323.5 | 321.2 | 323.4 | 305 |

## Successes by operation

| Group | Cases | Structured | Random 20% | Random 50% | Random 10/30/70/90% | Qwen 0.5B |
|---|---:|---:|---:|---:|---:|---:|
| min | 36 | 36 | 35.9 | 36 | 36 | 27 |
| max | 36 | 36 | 35.8 | 35.4 | 35.4 | 36 |
| sum | 36 | 36 | 36 | 35.6 | 36 | 36 |
| prod | 36 | 36 | 36 | 35 | 36 | 27 |
| mean | 36 | 36 | 36 | 36 | 36 | 36 |
| median | 36 | 36 | 36 | 36 | 36 | 35 |
| std | 36 | 36 | 35.9 | 35.6 | 36 | 36 |
| var | 36 | 36 | 35.9 | 35.6 | 36 | 36 |
| count | 36 | 36 | 36 | 36 | 36 | 36 |
| nunique | 36 | 36 | 36 | 36 | 36 | 36 |
| any | 36 | 33 | 2.7 | 21.4 | 33.9 | 34 |
| all | 36 | 34 | 34.5 | 34.9 | 35.6 | 26 |

## Why zeros matter

For any, an all-zero row can give False where the corresponding column gives True. If three new cells are independent, the chance that all three are zero is 0.8% at a 20% zero rate and 34.3% at a 70% rate. This illustrates one mechanism. Those probabilities describe a row before missing-value insertion, not case success.

On attempt four the evaluator inserts a missing value in the bottom-left cell for every method. This guarantees a count contrast on each input. All 36 additional structured successes at attempt four come from count.

## Paired seed totals

| Seed | Random 20% | Random 50% | Random 10/30/70/90% | Random 20% excluding any |
|---|---:|---:|---:|---:|
| 7219 | 396 | 411 | 428 | 393 |
| 7220 | 398 | 412 | 428 | 395 |
| 7221 | 395 | 418 | 430 | 393 |
| 7222 | 397 | 415 | 429 | 395 |
| 7223 | 398 | 412 | 427 | 395 |
| 7224 | 394 | 413 | 429 | 392 |
| 7225 | 399 | 410 | 430 | 395 |
| 7226 | 396 | 416 | 429 | 394 |
| 7227 | 397 | 413 | 431 | 395 |
| 7228 | 397 | 415 | 428 | 393 |

## Scope and replay

Python 3.12.10, NumPy 2.2.6, pandas 2.2.3. 36 numeric vectors from Series documentation are reused across 12 DataFrame operations. The case count includes correlated observations. Additional seeds change the proposed fills only. No developer comprehension or predictive accuracy was measured.

Each vector forms the first row of a square matrix, padding a singleton with zero. Each attempt samples the remaining cells using a common random stream per vector and seed. A zero has the indicated probability, with the remainder split evenly among 1, 2, a positive scale and its negative. All operations share each proposal. A case succeeds on the first equal-shape axis comparison with a finite difference beyond the numeric tolerance. All random outputs are checked against scalar reductions.

In the replay bundle, install requirements-transfer.txt and run the following commands. The first command scores the saved model responses offline. The second verifies each original random first hit and evaluates both new schedules. In baseline-audit.json, first_hits stores the first successful attempt or null for a miss.

    python -m examplelens.model_report
    python -m examplelens.baseline_audit
    python -m unittest discover -s tests
