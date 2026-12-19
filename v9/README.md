# ExampleLens 9.0 local tool

Use a fresh folder, Python 3.12 and the following PowerShell commands.

~~~powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -B -m unittest discover
& $py -B examplelens9.py issue.json
& $py -B examplelens9.py observations.json
~~~

No credentials are needed. The models use features of test names and issue text and were trained on 601 SWE-bench Verified and Multilingual tasks. This tool does not execute user tests. Both fixtures are illustrative. The training routines are in [learn9.py](learn9.py). See the public dataset descriptions for [Verified](https://huggingface.co/datasets/SWE-bench/SWE-bench_Verified) and [Multilingual](https://huggingface.co/datasets/SWE-bench/SWE-bench_Multilingual).

## Apply the research tool

Give examplelens9.py a local JSON file. See issue.json for an example. Use unique and stable candidate identifiers. With a query, the model returns a protected suite and a LightGBM baseline. Every fourth position can go to the model of missed cases. An eight-test order therefore preserves the first six baseline members. This guarantee is about membership only. Without query text the tool uses names and also returns a term-rarity comparison. The program recommends an order for a test runner. It cannot discover new input programs, assert correctness or inspect a whole repository from a filename.

For peer observations supply a list of ordinary target outputs, matching calibration lists per peer and aligned challenge outputs from each peer. JSON null denotes missing. Do not include target challenge answers. Compare a proposed answer against the actual target only after prediction. The strict tier tolerates full loss of a peer and one calibration observation. Review uses a half discount on one peer. Abstain supplies no expected answer. Treat review-tier alerts as suggestions to verify. A shared wrong value can survive every vote.



### Inputs and outputs

* [issue.json](issue.json) accepts a list of distinct test names in `candidates`, an optional `query` and a `budget` from 1 to 32. Pass these fields as JSON. Run the tests listed in `suite` with your own test runner.
* [observations.json](observations.json) contains `target`, `calibrations` and `observations`. Use matching family names for both dictionaries. The output contains one decision per challenge in the original order.
* A peer-based estimate can only select a value supplied by a peer. Independent implementations or specifications are useful when multiple releases share the same error.
