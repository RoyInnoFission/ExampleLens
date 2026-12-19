# ExampleLens prospective evaluation

Lock the source manifest before drawing a seed or downloading the new inputs. This is a local record, with no independent timestamp. No edits to the locked algorithms after the draw.

## Inputs

Primary set. Draw a new 128-bit seed from the operating system. Use it to generate 48 unique vectors with lengths 2 through 5. For each length use three signed dense vectors, three with a single nonzero, three constant vectors and three shuffled alternating pairs (length two can have two distinct values). Nonzero draws use independent signs and magnitudes from 0.01 to 100 in increments of 0.01. These are synthetic stress tests.

External set. Download UCI Banknote Authentication (dataset 267) after lock. Shuffle source rows using the draw XOR 267. Keep the first 24 distinct four-feature rows. Ignore the class. Score this set separately. The data may have appeared in model pretraining.

Reject repeats across both samples and finite, parseable vector rows from the earlier pandas and NumPy studies, including zero-padded singleton inputs. Save the seed, source archive, row numbers and inputs. No replacement based on scores. No prompt tuning.

## Comparison

Keep the twelve pandas operations, numeric tolerances, fixed first row, equal shapes and finite differences in the original study. Check pandas results against separate scalar reductions. Count every operation once at its first success. Use one shared matrix across all operations per attempt. Only the fourth trial receives a bottom-left missing value. Count is mechanically solved then. Invalid results earn no success and validation failures stop the run.

Compare the original one-shot repeat and zero fills, structured rules, random fills with 20%, 50% and varying 10/30/70/90% zero probabilities, and one constrained Qwen 0.5B run using the existing protocol. Random seeds 7219 to 7228. Use the original per-input seed mapping. Generate fresh model responses in dataset order, synthetic first. Compare the adaptive method against the identical first proposal with feedback disabled. Adaptive sees prior successful operation names, with no calls between scored proposals. Cost is matched in proposed matrices for four-trial methods. Feedback access and generation costs differ.

## Outcomes

Primary outcome is cumulative case success by four attempts on the new synthetic sample versus variable-density random. Secondary outcomes include external replication, one to three tries, operation breakdown, all operations solved per input, feedback versus the fixed version, and a count-excluded analysis. Keep one-shot controls at one trial. Report ten-seed random means and ranges. Use a descriptive paired 95% percentile bootstrap interval for the primary difference, resampling whole input vectors with replacement after averaging over seeds, 10000 draws, NumPy seed 8021. No claims about model training data, learner understanding or new operations.
