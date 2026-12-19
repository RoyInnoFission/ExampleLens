# ExampleLens 3.0

This study evaluates a frozen adaptive planner on five JavaScript projects. Keep v2 and v3 side by side. The two historical input sets overlap and must be reported separately. A success is a regression exposed by editing an initially passing input. See protocol.md, design.md and the [experiment guide](../EXPERIMENTS.md) for eligibility, examples and limitations.

## Reproduce on Windows

Use CPython 3.12.10, unmodified files and ordinary Python with assertions enabled. From the repository root in PowerShell, run the following commands. Use a short extraction path.

~~~powershell
python -m venv v2\.venv
.\v2\.venv\Scripts\python.exe -m pip install -r v2\extras-lock.txt
Set-Location v3
$py = "..\v2\.venv\Scripts\python.exe"
& $py -B lock.py
& $py -B examplelens3.py index --seed 0
& $py -B study.py --offline
& $py -B audit.py
& $py -B pynguin_inputs.py
& $py -B -m unittest -v test_v3
~~~

The index demonstration exposes a wrong answer. Change the task key, zero-based seed index, --limit or --arm parent_inputs for other traces. The recorded mode uses the saved results for each selected query. The offline study replays all search policies over observations.json. The audit checks scoring and adds the Hypothesis comparison. Pynguin inputs are read by static parsing. Some scripts rewrite derived files. Keep an untouched copy and retain both original locks. The lock digest is 30b16f817b2d78bad6fbe521f3209a17f9c344127ef767ec5c84dbf39f30a832. The second lock fixes the study design after patch inspection. Both are local integrity records.

## Execute the actual revisions

Use a disposable environment for historical code. Install Node.js 24.24.0 on PATH. With the same working folder and interpreter, run these steps. The first requires access to public GitHub archives. No npm install is needed.

~~~powershell
& $py -B fetch.py
& $py -B examples.py
& $py -B study.py
& $py -B audit.py --live
& $py -B examplelens3.py index --seed 0 --live
~~~

The fetcher checks the selected source files and test text against sources.json. It caches them under .sources. The worker loads only the named JavaScript modules and local imports in fresh Node processes with file access restricted. The runner executes parent, fix, fix, parent, checks determinism and compares all observations to the archive. The live audit rechecks controls and successful probes. To rerun the earlier development and numeric experiments, use evaluate.py and numeric.py with the same Python interpreter in v3.

## Planner and evidence

lens3.Planner(seed, candidates, baseline) receives the original vector, candidate vectors and the fixed program's starting result. Call ask() for a zero-based candidate index, then tell(index, status, fixed_output) after the query. Status is pass, value, exception or invalid. Stop on success or exhaustion. The planner ranks a bounded set of edits and adapts from prior executions. allocate handles the pooled budget. In numeric inputs a JSON null stands for NaN. The v2 order receives a human-provided task rule. After inspecting the fixes we assigned the missing-value rule to the three relevant tasks. Both planners share the allowed input domains. V3 receives no rule label. Input compatibility and the oracle still require human decisions.

- commits.csv and roster.json identify the selected fixes, including a negative control. examples.json records pre-fix input provenance.
- eligible.csv, methods.csv and scores.json give input-level comparisons, summaries and detailed results. Additional counts a distinct bug only when all starting inputs in that arm missed it. The exhaustive row gives the reachable ceiling within the candidate set. See audit.json for denominators, paired counts and Hypothesis runs.
- The primary budget is four edits per eligible input. The pooled scheduler has 4N queries with a cap of eight per input. Repeated inputs from the same commit are dependent.
- development.json and numeric.csv cover earlier data and stay separate from the new transfer results.

## Optional Pynguin regeneration

The archived five sets of generated tests and records are in pynguin. For a fresh experiment use another copy with the pynguin directory omitted. Create a separate environment from the archive root with python -m venv v2\validation\.pygen and install v2\validation\pygen.lock into it using pip install -r. In v3 run the following command in isolation.

~~~powershell
..\v2\validation\.pygen\Scripts\python.exe -B pynguin_inputs.py --generate
~~~

The generator executes Python wrappers over saved responses. Existing runs are reused. The first four emitted integers per task index candidate edits modulo the candidate count. Empty slots stay unused. Timed generation can vary. The reported values are for the archived outputs in proposals.json. This indirect input comparison does not assess native JavaScript testing by Pynguin. AmPyfier evidence in v2 is limited to public artifacts from a different study. There is no equivalent direct run on these projects.
