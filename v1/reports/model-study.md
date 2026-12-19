# Can a local coding model reveal the effect of changing axis?

ExampleLens · pandas transfer study · four candidates per input

Each method received the same 36 input vectors. Each vector was reused across 12 operations, giving 432 paired tasks. A successful edit changes a finite value at the same output position while preserving shape. A task counts once as soon as any of its permitted attempts works.

## Success within each attempt budget

| Up to | Structured | Random, seed 7219 | Qwen |
|---:|---:|---:|---:|
| 1 | 339/432 (78.5%) | 347/432 (80.3%) | 363/432 (84.0%) |
| 2 | 391/432 (90.5%) | 355/432 (82.2%) | 363/432 (84.0%) |
| 3 | 391/432 (90.5%) | 358/432 (82.9%) | 363/432 (84.0%) |
| 4 | 427/432 (98.8%) | 396/432 (91.7%) | 401/432 (92.8%) |

The ten random seeds solved 394–399 tasks at four attempts, averaging 91.8%. Qwen was sampled once per input. Its seed variability was not estimated.

## Where the methods disagree

Structured and Qwen both succeeded on 398 tasks. Structured alone succeeded on 29, Qwen alone on 3, and neither on 2.

| Operation (out of 36) | Structured | Random | Qwen |
|---|---:|---:|---:|
| min | 36 | 36 | 27 |
| max | 36 | 35 | 36 |
| sum | 36 | 36 | 36 |
| prod | 36 | 36 | 27 |
| mean | 36 | 36 | 36 |
| median | 36 | 36 | 35 |
| std | 36 | 36 | 36 |
| var | 36 | 36 | 36 |
| count | 36 | 36 | 36 |
| nunique | 36 | 36 | 36 |
| any | 33 | 3 | 34 |
| all | 34 | 34 | 26 |

## Where the fourth attempt helped

The fourth trial always inserts one missing value, independently of the proposal. That choice makes count particularly easy to distinguish. The following are new successes relative to the first three trials.

- structured gained 36 cases. count (36)
- random gained 38 cases. count (36), any (1), prod (1)
- qwen gained 38 cases. count (36), any (1), nunique (1)

On 24 of 36 inputs, Qwen proposed the same fill four times before the missing value was added. After excluding count, there are 396 combinations. Successes are structured (391), random (360), qwen (365).

## Checks at the input level

| Method | Vectors solved for every operation | Distinct matrices within vectors |
|---|---:|---:|
| structured | 31/36 (86.1%) | 144/144 |
| random | 3/36 (8.3%) | 144/144 |
| qwen | 24/36 (66.7%) | 90/144 |

## How the comparison was run

- [Qwen2.5-Coder 0.5B Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct-GGUF/tree/ebb2015119c907b064c512bf053e945850b5875f) Q4_K_M ran locally via llama-cpp-python 0.3.2. The prompt included the vector and operation names. It contained no test outputs or baseline scores.
- A grammar restricted the model to digits selecting zero, one, two, or a positive or negative scale. The model proposed the added rows. All three methods shared the original first row, singleton padding, square dimensions and a missing value in the fourth attempt. Duplicates consume budget. No response was executed as code.
- The model produced 2076 tokens after 6326 prompt tokens in 209.2 seconds of recorded generation calls. These timings exclude setup, verification and scoring.
- We checked pandas outputs against separate Python reductions. The comparison matches attempts, with different computation costs. The inputs were reused from a development study. This experiment does not establish generalization, learner comprehension or performance of larger models.

## Reproduction

The archive includes raw prompts, responses, seed totals and case-level results. Place qwen-candidates.json in reports next to the transfer results to replay using the project environment. The scorer requires no model weights.

    python -m examplelens.model_report
