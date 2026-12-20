# Supplement S1 · Replay of generated examples on archived rounding outputs

The study in Section 5.4 of the paper concerns nine intended modes and 110 manifestations of a confirmed repair. Here we also apply the generated designs to all 176 executable releases in Study C. The designs were developed after the authorship workflow had access to the results. This is a sensitivity analysis on the same data.

We compute the possible competing rules at distance at most one for clean consensus and distance at most two for guaranteed consensus. The second calculation applies Proposition 2 with the reference mode as the intended behaviour. The independent transcript enumeration in synthesis_eval.py provides a check on the resulting operation-level counts. The release adapter uses the half-up rule on non-ties for unspecified nearest interfaces, as in Study C. Across all generated designs, the clean and guaranteed counts coincided on these intended modes.

| Generated labels | Protected outputs / 591,850 | Abstentions | Hits / 648 | False alerts | Misleading alerts |
|---|---:|---:|---:|---:|---:|
| 8 | 437,399 | 154,451 | 351 | 0 | 0 |
| 9 | 466,255 | 125,595 | 399 | 0 | 0 |
| 12 | 539,422 | 52,428 | 648 | 0 | 0 |
| 16 | 556,222 | 35,628 | 648 | 0 | 0 |
| 18 | 572,650 | 19,200 | 648 | 0 | 0 |

The original frozen eight-label exact method caught all 648 discrepancies with clean labels while issuing 458,830 answers. Generating eight new labels reduced the clean hit count to 351, even though it increased robust coverage across the nine modes in Table 6. Changing the distribution of operations can change the preferred design. The twelve-label exploratory result uses four more answers than the primary evaluation. The data contain only one newly corroborated defect. The remaining disagreements do not warrant separate claims of defect discovery.

Run python -B v11/synthesis_replay.py from the extracted replication root to check synthesis-replay.csv. The always rows count positions protected for all allowed transcripts, with other positions treated as abstentions. These are conditional guarantees under the finite model. Missing specifications can produce wrong answers, as shown by the calendar control in Section 6.
