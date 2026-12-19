# ExampleLens 2.0 | Evidence map

This targeted review supports the design and assesses overlap. It is a screening log for an engineering paper. Coverage is incomplete. No claim of priority, exhaustive indexing, dual independent screening or systematic-review completeness is warranted.

## Search and selection

Search date recorded by the project machine was 19 December 2026. Web searches covered publisher pages, author-hosted manuscripts and arXiv. English-language empirical or methodological papers were eligible if they dealt with API behaviour examples, automatically distinguishing program variants, Python test generation, extending existing tests, adequacy of mutation analysis, or reducing a test suite. Exclude generic product pages, testing tutorials, unrelated API security or network testing, duplicate versions and papers without inspectable bibliographic or abstract evidence. Prefer the published version when identifiable. Screening was by one assistant at title and abstract level, with selected full-text passages. A reproducible bibliographic database export, citation chasing, independent duplicate screening and a complete exclusion log are outstanding.

| Search terms used (abridged) | Retained primary source | Overlap and distinction |
|---|---|---|
| API behaviour examples synthesis | [Karlsson et al., Exploring API behaviours through generated examples, 2024](https://doi.org/10.1007/s11219-024-09668-2) | Behavioural examples from black-box exploration. Our target fixes an API and varies one specified option. |
| mutation-driven generation unit tests oracles | [Fraser and Zeller, Mutation-driven Generation of Unit Tests and Oracles, ISSTA 2010](https://www.st.cs.uni-saarland.de/publications/details/fraser-issta-2010/) | Mutant distinguishing tests and assertions already exist. The new question is how small an edit to a supplied input is sufficient under a narrow API-specific contract. |
| DSpot test improvement mutation | [Danglot et al., Automatic Test Improvement with DSpot](https://arxiv.org/abs/1811.08330) | Java test amplification and mutation-oriented selection. Existing amplification techniques must be acknowledged. |
| AmPyfier Python test amplification | [Schoofs et al., AmPyfier, 2022](https://doi.org/10.1002/smr.2490) | Python test amplification is established. Our corpus does not support comparisons of overall test-suite effectiveness against this tool. |
| automated test generation Python Pynguin | [Lukasczyk et al., An Empirical Study of Automated Unit Test Generation for Python](https://arxiv.org/abs/2111.05003) | General-purpose generation for Python. A direct whole-project comparison would need a common instrumentation and time budget. |
| empirical evaluation property-based testing Python | [An Empirical Evaluation of Property-Based Testing in Python, OOPSLA 2025](https://2025.splashcon.org/details/OOPSLA/102/An-Empirical-Evaluation-of-Property-Based-Testing) | Motivates a property-based comparison. The integer-draw baseline here is limited to proposal order and excludes shrinking. |
| software test suite minimization representative tests | [Harrold, Gupta and Soffa, A Methodology for Controlling the Size of a Test Suite, 1993](https://doi.org/10.1145/152388.152391) | Reducing a suite subject to coverage obligations is established. We use exact enumeration to bound the number of shared inputs on small groups. |
| mutants substitute for real faults | [Just et al., Are Mutants a Valid Substitute for Real Faults in Software Testing?, FSE 2014](https://homes.cs.washington.edu/~rjust/publ/mutants_real_faults_fse_2014.pdf) | Artificial and historical faults need separate evidence. We keep the two outcome tables separate. |

## Supplemental Crossref screen

The follow-up bibliographic search is reproducible from bibliography.py and its frozen results/crossref.csv. Six ranked queries, up to 40 results each, were restricted to 1990 through June 2026. Search rank is time dependent. Of 240 returned items, 234 had distinct DOIs. The journal and proceedings filter removed 65. Of the remainder, 11 lacked a scope keyword and 38 lacked a method keyword. A single assistant scanned 120 remaining titles. The screen label is the candidate stage, not a claim of full-text inclusion. This supplements the targeted reading list above. No estimate of recall is available.

The title screen specifically surfaced three useful comparisons for further assessment.

- [MPChecker, 2025](https://doi.org/10.1145/3728945) compares code and documentation constraints across multiple API parameters. ExampleLens compares normalized returns of two settings under one implementation.
- [ArrayDiff, 2026](https://doi.org/10.1145/3808162) uses API requirements to drive differential tests across array programming implementations. Its published scope overlaps the transfer experiment. A direct implementation comparison has not been run.
- [Morisaki et al., 2024](https://doi.org/10.1109/SANER-C62648.2024.00029) addresses generating Python library tests from downstream projects' test suites. Our archive sampling only transfers literals. This distinction should stay visible when judging realism.

## Assessment

The defensible candidate contribution is the empirical study of a small, auditable edit domain for single-parameter alternatives, combined with a reproducible benchmark, case-level evidence and a search-order ablation. Enumerating small sets in cost order, set cover, test amplification, mutation testing and output comparison are all established techniques. The current search does not prove the absence of a closer method. Future screening should specifically cover API parameter mutation operators, distinguishing inputs, differential test generation, oracle stability, counterexample minimization and constrained test amplification. The main unresolved validation question is whether the gain survives realistic, naturally occurring test inputs and whole project suites.
