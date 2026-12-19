# ExampleLens · First experiment

Open this folder in Cursor. In the integrated PowerShell terminal run

```powershell
.\run.cmd
```

The launcher tries a project virtual environment, the local Codex Python runtime, then the Windows Python launcher or Python on PATH. The pilot needs Python 3.10+ and no third-party packages. If you already have a Python environment, you can run `python option_examples.py --test` and `python pilot.py` directly.

## Read the results

Open `results.json`. Each record contains a pair of actual output strings. Only the named option changes. The original two documentation cases are adapted from the [Python 3.12 JSON documentation](https://docs.python.org/3.12/library/json.html). The target labels are provisional human choices. The third example was constructed for this exercise.

The pretty-printing example illustrates indentation. Its keys happen to be sorted already. Changing the sort option alone would hide that effect, but sorting is incidental to the example's purpose. This is why you need to label intent before scoring examples.

## Five-minute exercise

1. In `cases.json`, change the **synthetic** input from `{"a": 1, "b": 2}` to `{"b": 2, "a": 1}`. Preserve key order when saving.
2. Predict which result will change, then rerun `.\run.cmd`.
3. Check that the last row changes from hidden to visible. The suggested replacement disappears. Restore the original ordering when done.

The pilot handles only flat objects and two settings of json.dumps. It compares serialized text and tries reversing the input key order when sorting is invisible. It never executes text from the dataset. Output is overwritten each time. Preserve versioned copies of real experiments separately.

## Continue the experiment

See the [expanded study](../README.md) for text wrapping, reference checks, numerical options and a local model comparison. A change in output alone cannot establish that an example is easier to understand.
