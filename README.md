# Self-Organizing Search Lists — Week 1 Supplement and Week 2 Evidence

C++11 project comparing three sequential-search list strategies:

- **Static**: never changes the order after a search.
- **Move-To-Front (MTF)**: moves a found node to the head.
- **Transpose**: swaps a found node with its predecessor.

## Contents

- `list.h`: doubly linked list and the three strategies. `appendUnique()` is a fast initializer for a known-unique list; use `insert()` when duplicate checking is required.
- `workload.h`: deterministic RNG and workload generators.
- `theory.h`: expected-comparison formulas used by the original experiment.
- `experiment.cpp`: original Week 1 experiment and its output files.
- `tests.cpp`: test suite; expected result for this submitted version is 35 passed, 0 failed.
- `scale_experiment.cpp`: preliminary scale experiment at n = 1,000, 10,000, 100,000.
- `trace_experiment.cpp`: phase-shifting synthetic access trace and cost-over-time CSV.
- `test_results.txt`, `experiment_output.txt`, `scale_output.txt`, `trace_output.txt`: captured output from actual runs in this environment.
- `cost_over_time.csv`, `cost_long_run.csv`, `trace_cost_over_time.csv`, `scale_results.csv`: machine-readable experiment data.
- `trace_cost_over_time.png`, `scale_results.png`: generated plots from the CSV outputs.
- `WEEK2_REPORT.md`: report draft, theory, results, and limitations.
- `SELF_EXPLANATION.md`: explanation for each requirement and defense prompts.
- `AI_USAGE_LOG.md`: transparent AI-use log.
- `HAND_TRACE.md`: hand-worked example and edge-case evidence.
- `SCALE_AND_TRACE_PLAN.md`: trace design and scale plan.

## Build and run (Linux/macOS with g++)

```bash
g++ -std=c++11 -O2 tests.cpp -o tests
./tests

g++ -std=c++11 -O2 experiment.cpp -o experiment
./experiment

g++ -std=c++11 -O2 trace_experiment.cpp -o trace_experiment
./trace_experiment

g++ -std=c++11 -O2 scale_experiment.cpp -o scale_experiment
./scale_experiment 20000
```

The scale program accepts the number of queries per list size. The submitted `scale_results.csv` was generated with 20,000 queries for each n. This is a **preliminary scale comparison**, not a convergence/steady-state claim. At n = 100,000, 20,000 requests are not enough to thoroughly train the 20,000-item hot set; the report states this limitation.

## Build and run (Windows MinGW)

Open PowerShell in this folder and run:

```powershell
g++ -std=c++11 -O2 tests.cpp -o tests.exe
.\tests.exe

g++ -std=c++11 -O2 experiment.cpp -o experiment.exe
.\experiment.exe

g++ -std=c++11 -O2 trace_experiment.cpp -o trace_experiment.exe
.\trace_experiment.exe

g++ -std=c++11 -O2 scale_experiment.cpp -o scale_experiment.exe
.\scale_experiment.exe 20000
```

## Reproducibility notes

- The tests and experiments use fixed seeds where stated in code.
- The `tests.cpp` output is captured in `test_results.txt`.
- The CSVs are the source data for the PNG plots; regenerate plots with Python 3 and Matplotlib if needed.
- The synthetic trace is documented in `SCALE_AND_TRACE_PLAN.md`; it does not claim to be a real user's click log.
- Do not claim a remote repository URL until this project has actually been pushed to a repository host. See `REPOSITORY_SETUP.md`.
