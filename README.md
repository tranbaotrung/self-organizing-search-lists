# Self-Organizing Search Lists — Final Round 

**Student:** Trần Nguyễn Bảo Trung (MSSV: `25110070`)  
**Course:** Data Structures and Algorithms (`DASA240179E_01FIE`) — HCMUTE  
**Supervisor (GVHD):** Huỳnh Xuân Phụng  
**Round 1 Starting-Point Repository:** https://github.com/khanggia1122-bot/Self-Organizing-Search-Lists- (MSSV: `25110029`, Tran Gia Khang)

C++11 project comparing three sequential-search list strategies:

- **Static**: searches sequentially without changing element order.
- **Move-To-Front (MTF)**: moves a found node to the head of the list.
- **Transpose**: swaps a found node with its immediate predecessor.

---

## Per-File Attribution (Round 1 vs. Week 2 vs. Week 3 vs. Week 4)

Verified by SHA-256 comparison against the Round 1 repository (`khanggia1122-bot/Self-Organizing-Search-Lists-`):

| File / Path | Origin | Status / Contribution Summary |
| :--- | :--- | :--- |
| `experiment.cpp` | Round 1 (`25110029`) | Unmodified (byte-for-byte identical to Round 1) |
| `tests.cpp` | Round 1 (`25110029`) | Unmodified (byte-for-byte identical to Round 1; 35 tests) |
| `theory.h` | Round 1 (`25110029`) | Unmodified (byte-for-byte identical to Round 1) |
| `workload.h` | Round 1 (`25110029`) | Unmodified (byte-for-byte identical to Round 1) |
| `list.h` | Round 1 (`25110029`) + Week 2 (`25110070`) | Modified in Week 2: added `appendUnique(int key)` (11 lines) for O(1) initialization on known-unique keys |
| `trace_experiment.cpp` | Week 2 (`25110070`) | Added: 4-phase synthetic access trace experiment (200,000 queries) |
| `scale_experiment.cpp` | Week 2 (`25110070`) | Added: preliminary scale experiment (`n = 1k, 10k, 100k`) |
| `HAND_TRACE.md`, `SCALE_AND_TRACE_PLAN.md`, `WEEK1_SUPPLEMENT.md`, `WEEK2_REPORT.md`, `REPOSITORY_SETUP.md` | Week 2 (`25110070`) | Added: documentation, hand-trace, theory, and Week 2 report |
| `test_results.txt`, `experiment_output.txt`, `scale_output.txt`, `trace_output.txt`, `*.csv`, `trace_cost_over_time.png`, `scale_results.png` | Week 2 (`25110070`) | Added: Week 2 experimental outputs and plots |
| `run_all.bat`, `run_all.sh`, `.gitignore` | Week 2 (`25110070`) | Added: build/run helper scripts and ignore rules |
| `scripts/preprocess_apache_trace.py`, `data/apache_trace_queries.txt`, `data/apache_trace_metadata.txt` | Week 3 (`25110070`) | Added: public Apache HTTP access log preprocessing pipeline and anonymized trace (`n = 1,212`, `q = 9,091`) |
| `real_trace_experiment.cpp`, `scripts/run_and_plot_real_trace.py`, `real_trace_cost_over_time.csv`, `real_trace_output.txt`, `real_trace_cost_over_time.svg` | Week 3 (`25110070`) | Added: real public trace experiment, `OPT_static` competitive-ratio verification, and learned cost curve plot |
| `.github/workflows/ci.yml` | Week 3 (`25110070`) | Added: GitHub Actions CI to compile and execute all tests and experiments on `ubuntu-latest` |
| `WEEK3_REPORT.md` | Week 3 (`25110070`) | Added: Week 3 report with working hours |
| `FINAL_REPORT.md`, `DEFENSE_SLIDES.md`, `ORAL_DEFENSE_GUIDE.md`, `WEEK4_REPORT.md` | Week 4 (`25110070`) | Added: comprehensive final project report, oral defense slides, live code/proof Q&A guide, and Week 4 report |
| `README.md`, `DEVELOPMENT_LOG.md`, `SELF_EXPLANATION.md`, `AI_USAGE_LOG.md` | Weeks 2–4 (`25110070`) | Iteratively updated through Week 4 with complete attribution, dated development log, final self-explanation, and full AI usage log |

See [FINAL_REPORT.md](FINAL_REPORT.md) for the consolidated final project report and [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md) for the chronological history across Round 1 and Weeks 1–4.

---

## Build and Run

### Linux / macOS (`g++`)

```bash
g++ -std=c++11 -O2 -Wall -Wextra tests.cpp -o tests && ./tests
g++ -std=c++11 -O2 -Wall -Wextra experiment.cpp -o experiment && ./experiment
g++ -std=c++11 -O2 -Wall -Wextra trace_experiment.cpp -o trace_experiment && ./trace_experiment
g++ -std=c++11 -O2 -Wall -Wextra real_trace_experiment.cpp -o real_trace_experiment && ./real_trace_experiment
g++ -std=c++11 -O2 -Wall -Wextra scale_experiment.cpp -o scale_experiment && ./scale_experiment 20000
```

### Windows (MinGW / MSYS2 `g++`)

```powershell
g++ -std=c++11 -O2 -Wall -Wextra tests.cpp -o tests.exe
.\tests.exe

g++ -std=c++11 -O2 -Wall -Wextra real_trace_experiment.cpp -o real_trace_experiment.exe
.\real_trace_experiment.exe
```

> **Note for Windows Smart App Control environments:** If Windows Application Control blocks executing locally compiled unsigned `.exe` binaries, you can verify compilation locally with `g++ -std=c++11 -O2 -Wall -Wextra`, run the exact Python mirror (`python3 scripts/run_and_plot_real_trace.py`), and inspect the live Linux execution logs in the repository's **GitHub Actions** workflow (`.github/workflows/ci.yml`).

---

## Public Access Trace Reproducibility

1. Source dataset: **Elastic Examples — Apache HTTP Access Logs** (Apache 2.0 License)  
   `https://github.com/elastic/examples/blob/master/Common%20Data%20Formats/apache_logs/apache_logs`
2. Download the raw log to `data/apache_logs_raw.txt` (excluded from Git via `.gitignore` so client IPs are never committed).
3. Run preprocessing:
   ```bash
   python3 scripts/preprocess_apache_trace.py
   ```
   This strips client IPs, referrers, and User-Agent strings, filters to `GET` requests with HTTP `200`, strips query strings, and maps each distinct URL path to an integer key `0..1211` in chronological order (`9,091` queries saved to `data/apache_trace_queries.txt`).
4. Run the C++ experiment (`./real_trace_experiment`) or Python mirror + plotter (`python3 scripts/run_and_plot_real_trace.py`).
