# ExampleLens 12.0 | private replication package

This bundle reproduces the version 12 additions to the paper. The full numerical and earlier text studies retain their own archives. This version includes the small set of version 11 modules imported by the optimizer. The local locks are integrity checks and are not an externally timestamped preregistration.

## Reproduce offline

Use an extracted copy with its v11 and v12 directories alongside each other. Run from their parent with CPython 3.12.10 and NumPy 2.2.6. A different Python or zlib build may serialize the same JSON differently.

    python -m pip install numpy==2.2.6
    python -B v12/verify12.py
    python -B v12/verify12.py --full
    python -B v12/segment12.py 17.0.0 "Hello 🇮🇳"

Default mode checks the distribution inventory, five local locks, 15 unit and evidence tests, repeated repair observations and single-error robustness. Full mode also regenerates the forecasts and all three score panels from compressed records. No target is installed. The Unicode CLI and the segmentation module require only standard Python and the supplied character tables. Output lists grapheme lengths in Unicode scalar values. The result is not a display-width calculation.

## Studies and limitations

- Unicode. unicode.csv contains the historical suite and separate 18.0 test. unicode-replay.csv rescores only the stored 11.1 observations. Old inputs included wrapped and emoji records. Of 853 official Unicode 18 rows, 87 distinct input strings were absent from prior test sets. The segmenter uses Unicode properties and explicitly specified boundary rules. It neither calls ICU nor infers these rules from examples. The Unicode 18 branch implements the updated conjunct rule.
- F. protocol.md defines five domains. 239 candidates include 224 executed releases. Note the distinction between individual APIs, composed operations and independent project identities. metrics.csv compares all schedules, the declarative reference and the weaker structural checks. Equal predictions do not imply superiority. Earcut fixtures are limited to integer-coordinate simple rings under 451 vertices. Passing the area condition is necessary but insufficient. The eligible upstream fixtures are regression-enriched, and no issue labels enter selection.
- G. followup.md describes patches. 155 candidate versions plus one helper appear in record-roster.json. The interpreter is independent of the patch generators. Only the bounded JSON subset has been tested. record-flow.csv includes unavailable, inconsistent, value-mismatch and invalid-script counts separately. The historical packages use the same pointer helper where applicable. Linux, native Node and other Python versions have not been studied. Two runs cannot exclude every type of instability.
- Evidence. evidence.csv lists transitions, links and grouped mechanisms. The 936 witness occurrences are clustered in eight projects. Compare 18 candidate transitions, 15 conservative groups and eight package identities, not 936 unrelated defects. The number of roots is unknown. For F, confirmation.gz records both releases in QuickJS 1.19.4 after discovery in QuickJS-NG 0.18.0.2. The engines share ancestry. Each repeated arm includes 20 clean positions. For G, record-consumer.gz holds paired results from jsonpatch 1.33, a different consumer for JS producers but a same-family control for Python. record-evidence.json records source markers, source digests, public release URLs and explanations. The markers are post hoc corroboration. They do not prove that a particular hunk alone caused the change.
- Sensitivity. repair-robustness.csv counts the positions protected over all single substitutions. A single fresh symbol suffices for all values absent from a queried coordinate. The pair criterion ties the exact selector on these repairs. Most fitted relations are highly constrained by design. Agreement with a reference built from the same contract cannot estimate population precision. Project-disjoint means absent from the earlier study target rosters, not unknown to the public or to model training.

## Optional archive reconstruction

Fresh historic execution is not needed for offline replication. Public sources and environments may change. Use a separate, isolated, disposable environment for archived programs. The supplied scripts use no npm lifecycle scripts. Original JavaScript code ran in bounded QuickJS contexts and the Python target workers ran with isolated imports. The worker directory must not contain unrelated data. Fixtures are from a pinned upstream tag. Keep prior lock files and source inventories, which may differ from current online metadata.

- U. ucd_fetch.py tables reads public Unicode data. The stored prior-* files were copied from v11/transfer_text before running unicode_audit.py --prepare. The package already includes these and the lock. ucd_fetch.py test collects the new conformance rows. unicode_audit.py scores them.
- F. acquire.py scratch list records the registries and fixtures. design12.py generates and freezes projections. Install quickjs-ng==0.18.0.2 into scratch/engine and quickjs==1.19.4 into scratch/confirm with pip --no-deps --no-cache-dir --target in separate commands. For each package P in acquire.names use acquire.py scratch/P P. Run replay12.py scratch P with the same name. After all seven, use score12.py and confirm12.py scratch. Preserve traces and check them before disposing of the scratch files.
- G. records.py freezes the JSON pairs and predictions. Install quickjs-ng==0.18.0.2 into scratch/docengine. Use records_fetch.py scratch/docs, record_run.py scratch, record_score.py, crosscheck12.py scratch and source_check.py scratch, then audit12.py and robust12.py. Use python -B v12/ before each script name. Remove only this stage's temporary downloads and imported wheel files after verification.
- All retained JSON and gzip files are data. Existing files are checked for identical content. Fresh Python hash randomization can change patch ordering or change which responses are unstable. A differing reconstruction should be reported separately. Recorded scoring and forecast regeneration are deterministic under the study environment.

The Unicode and Earcut license notices are included. Third-party library archives, credentials and the private paper are excluded.
