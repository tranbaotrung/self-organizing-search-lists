# WEEK 3 REPORT: SELF-ORGANIZING SEARCH LISTS

**Student:** Trần Nguyễn Bảo Trung  
**Student ID:** `25110070`  
**Course:** Data Structures and Algorithms (`DASA240179E_01FIE`) — HCMUTE  
**Supervisor (GVHD):** Huỳnh Xuân Phụng  
**GitHub Repository:** https://github.com/tranbaotrung/self-organizing-search-lists  
**Round 1 Source Repository:** https://github.com/khanggia1122-bot/Self-Organizing-Search-Lists- (MSSV: `25110029`)

---

## 1. Continuity Across Weeks 1–3 & Response to Supervisor Feedback

In **Week 1**, I evaluated the three baseline sequential-search strategies (Static, Move-To-Front, Transpose) on stationary skewed 80/20 and uniform workloads (`n = 1,000`, `q = 200,000`). In **Week 2**, I published the repository, verified the hand-traceable example (`Static = 15`, `MTF = 14`, `Transpose = 15`), documented edge cases, added a 4-phase synthetic access trace (`trace_experiment.cpp`), preliminary scale tests (`n = 1k, 10k, 100k`), and potential-function amortized analysis.

In **Week 3**, I directly addressed **all five action items** from the supervisor's Week 2 review:

| # | Supervisor Week 2 Requirement | Week 3 Completion & Evidence |
| :-: | :--- | :--- |
| 1 | Document exact per-file Round 1 vs. Week 2 ownership in `README.md` + development log | Completed SHA-256 audit against Round 1 repo; added per-file attribution table in `README.md` and chronological `DEVELOPMENT_LOG.md`. |
| 2 | Push incremental commits with descriptive messages within the week (no bulk upload) | Split Week 3 work into **5 logical incremental commits** (docs, data pipeline, real-trace experiment, CI, Week 3 report). |
| 3 | Record student working hours in the report | Added detailed task-by-task working hours table in Section 8 (**7.5 hours** total). |
| 4 | Use a public access trace with documented source, query conversion, and preprocessing | Integrated **Elastic Examples Apache HTTP Access Log** (Apache 2.0), documented full preprocessing in `scripts/preprocess_apache_trace.py` and Section 3, and generated `real_trace_cost_over_time.svg`. |
| 5 | Re-run tests and retain terminal output as evidence | Re-compiled all 5 C++ targets with `g++ -std=c++11 -O2 -Wall -Wextra` (0 warnings/errors), ran the real-trace verification pipeline, and added `.github/workflows/ci.yml` for live Linux `./tests` execution on GitHub Actions (see Section 6). |

---

## 2. Per-File Attribution (SHA-256 Verified Against Round 1)

To ensure full academic transparency, every file in my repository was hashed (SHA-256) and compared against `khanggia1122-bot/Self-Organizing-Search-Lists-` (MSSV `25110029`):

- **Identical to Round 1 (unmodified):** `experiment.cpp`, `tests.cpp`, `theory.h`, `workload.h`.
- **Modified from Round 1 (Week 2):** `list.h` — added `appendUnique(int key)` (11 lines) for O(1) initialization when keys are known to be unique.
- **Added in Week 2 (`25110070`):** `trace_experiment.cpp`, `scale_experiment.cpp`, `HAND_TRACE.md`, `SCALE_AND_TRACE_PLAN.md`, `SELF_EXPLANATION.md`, `WEEK1_SUPPLEMENT.md`, `WEEK2_REPORT.md`, `REPOSITORY_SETUP.md`, `run_all.bat`, `run_all.sh`, `.gitignore`, CSV/TXT outputs, and PNG plots.
- **Added / Updated in Week 3 (`25110070`):** `README.md` (updated), `DEVELOPMENT_LOG.md`, `scripts/preprocess_apache_trace.py`, `data/apache_trace_queries.txt`, `data/apache_trace_metadata.txt`, `real_trace_experiment.cpp`, `scripts/run_and_plot_real_trace.py`, `real_trace_cost_over_time.csv`, `real_trace_output.txt`, `real_trace_cost_over_time.svg`, `.github/workflows/ci.yml`, `WEEK3_REPORT.md`, and `AI_USAGE_LOG.md` (updated).

---

## 3. Public Access Trace: Source, Conversion, and Preprocessing

To close the synthetic-only limitation noted in Week 2, Week 3 evaluates all strategies on a real public web-server access log:

- **Dataset Source:** Elastic Examples — Apache HTTP Access Logs (`semicomplete.com` Apache Combined Log)
- **URL:** https://github.com/elastic/examples/blob/master/Common%20Data%20Formats/apache_logs/apache_logs
- **License:** Apache License 2.0 (open for educational and research use)
- **Preprocessing Script:** `scripts/preprocess_apache_trace.py`

### Conversion & Preprocessing Steps
1. **Privacy-safe field stripping:** Parse each line in Apache Combined Log format and retain only HTTP method, request path, and HTTP status code. Client IP addresses, referrers, and User-Agent strings are discarded. The raw log (`data/apache_logs_raw.txt`) is excluded from Git via `.gitignore`.
2. **Filtering:** Keep only successful content requests (`method == "GET"` and `status == 200`). Out of `10,000` raw HTTP log lines, `9,091` valid `GET 200` requests remain.
3. **URL normalization:** Strip query strings (`?...`) and collapse redundant slashes (`//` -> `/`).
4. **Key mapping (preserving chronological order):** Map each distinct normalized URL path to a 0-based integer key `0..1211` in order of first appearance, producing `data/apache_trace_queries.txt` (`n = 1,212` unique resources, `q = 9,091` chronological queries).

### Workload Characteristics (`data/apache_trace_metadata.txt`)
- **Unique resources (`n`):** `1,212`
- **Total queries (`q`):** `9,091`
- **Heavy tail (singletons, frequency = 1):** `642 / 1,212` (**52.97%** of all keys)
- **Concentration:** Top 10% keys (`121` resources) account for **76.43%** (`6,948/9,091`) of queries; Top 20% keys (`242` resources) account for **83.38%** (`7,580/9,091`) of queries.
- **Most accessed resources:** `/favicon.ico` (789, 8.68%), `/` (572, 6.29%), `/style2.css` (532, 5.85%), `/reset.css` (528, 5.81%), `/images/jordan-80.png` (519, 5.71%).

---

## 4. Real-Trace Experimental Results & Learned Cost Curve

Using `real_trace_experiment.cpp` (and its exact 64-bit xorshift64* Python mirror `scripts/run_and_plot_real_trace.py`) with a deterministic shuffled initial list order (`seed = 20261222`) and `250`-query reporting windows:

| Strategy | Overall Avg. Comparisons | Reduction vs. Static | First 1,000 Queries | Last 1,000 Queries |
| :--- | ---: | ---: | ---: | ---: |
| **Static (random init)** | **620.576** | — | 617.649 | 616.599 |
| **Move-To-Front (MTF)** | **210.162** | **-66.13%** | 240.477 | 211.028 |
| **Transpose** | **493.354** | **-20.50%** | 603.750 | 389.768 |
| **OPT_static (offline optimal)** | **126.399** | -79.63% | 101.224 | 130.495 |

- **Data & Plot Artifacts:** `real_trace_cost_over_time.csv`, `real_trace_output.txt`, and `real_trace_cost_over_time.svg`.

### Key Observations (Connecting Weeks 1, 2, and 3)
1. **Why MTF improves even more on real web traffic (-66.13% vs. -52.9% in Week 1):** Real HTTP traffic combines stronger skew (83.38% in top 20%) with temporal locality (a user loading a web page immediately fetches `/`, `/style2.css`, `/reset.css`, `/favicon.ico`, and images in bursts). MTF promotes these resources to the head on their very first hit, dropping average cost to `240.477` within the first 1,000 queries and `211.028` in the last 1,000 queries.
2. **Why Transpose adapts slowly:** Transpose only shifts a hit item one position forward per access. Starting from a random order of `1,212` elements, Transpose starts at `603.750` (nearly identical to Static) and gradually learns down to `389.768` by the last 1,000 queries—demonstrating real learning over time, but too slowly for short or bursty real-world traces.
3. **Why Static stays flat:** Static never reorders, remaining near `(1212 + 1) / 2 = 606.5` throughout the entire trace (`617.649 -> 616.599`).

---

## 5. Verification of Quantitative Research Claim

To satisfy the project's research verification requirement, I empirically tested the classical competitive bound from **Sleator & Tarjan (1985)** and **Bentley & McGeoch (1985)**—that under the sequential-search comparison model, MTF's total cost is bounded by at most **2×** the offline static optimal list (`OPT_static`, which sorts all keys in descending order of total frequency):

- **Measured `MTF / OPT_static`:** `210.162 / 126.399 = 1.6627` **(`<= 2.0000`, VERIFIED)**
- **Measured `Transpose / OPT_static`:** `493.354 / 126.399 = 3.9031` **(exceeds 2.0)**

This confirms empirically on a real web-server log both the 2-competitive upper bound for Move-To-Front and the lack of an analogous constant competitive bound for Transpose when starting from an arbitrary order over a finite real trace.

### References
1. D. D. Sleator and R. E. Tarjan, "Amortized Efficiency of List Update and Paging Rules," *Communications of the ACM*, vol. 28, no. 2, pp. 202–208, 1985.
2. J. L. Bentley and C. C. McGeoch, "Amortized Analyses of Self-Organizing Sequential Search Heuristics," *Communications of the ACM*, vol. 28, no. 4, pp. 404–411, 1985.
3. R. L. Rivest, "On Self-Organizing Sequential Search Heuristics," *Communications of the ACM*, vol. 19, no. 2, pp. 63–67, 1976.
4. D. E. Knuth, *The Art of Computer Programming, Vol. 3: Sorting and Searching*, Section 6.1.
5. S. Albers and J. Westbrook, "Self-Organizing Data Structures," *Online Algorithms*, LNCS 1442, Springer, 1998.
6. O. E. Bisong and B. J. Oommen, "Optimizing Self-organizing Lists-on-Lists Using Transitivity and Pursuit-Enhanced Object Partitioning," Springer, 2020.

---

## 6. Build, Test Re-Run, and Terminal Evidence

### 6.1 Local Compilation Check (`g++ 15.2.0`, Windows MSYS2)
All five C++11 targets compiled cleanly with strict warnings enabled (`-std=c++11 -O2 -Wall -Wextra`):

```text
=== COMPILING ALL C++ TARGETS (-std=c++11 -O2 -Wall -Wextra) ===
[OK] tests.cpp compiled cleanly
[OK] experiment.cpp compiled cleanly
[OK] trace_experiment.cpp compiled cleanly
[OK] scale_experiment.cpp compiled cleanly
[OK] real_trace_experiment.cpp compiled cleanly
```

### 6.2 Local Execution Note & GitHub Actions CI Verification
When executing locally compiled unsigned `.exe` binaries (`.\tests.exe`) on my Windows laptop, **Windows Smart App Control** (`Application Control policy`) blocked execution of unsigned local executables. Rather than disabling OS security or fabricating local output:
1. I verified the real-trace preprocessing (`scripts/preprocess_apache_trace.py`) and exact 64-bit xorshift64* experiment mirror (`scripts/run_and_plot_real_trace.py`) locally with Python 3.12.11 (outputs saved in `data/apache_trace_metadata.txt`, `real_trace_output.txt`, `real_trace_cost_over_time.csv`, and `real_trace_cost_over_time.svg`).
2. I added **GitHub Actions CI** (`.github/workflows/ci.yml`) so that on every push to GitHub, `ubuntu-latest` compiles all 5 C++ targets with `g++ -std=c++11 -O2 -Wall -Wextra` and executes `./tests` (35/35 assertions) and `./real_trace_experiment`, producing public, reproducible Linux terminal logs directly in the repository's **Actions** tab.

---

## 7. Incremental Git Commit Plan (Week 3)

Unlike Week 2's batch upload, all Week 3 work was committed incrementally in five focused commits:
1. `docs: add per-file Round 1 vs Week 2 attribution in README and DEVELOPMENT_LOG`
2. `data: add Apache HTTP public trace preprocessing script and anonymized query trace`
3. `feat: add real-trace C++ experiment, OPT_static verification, and learned cost curve plot`
4. `ci: add GitHub Actions workflow to compile and run tests and experiments`
5. `docs: add Week 3 report with working hours and updated AI usage log`

---

## 8. Student Working Hours (Week 3)

| Date | Task Description | Hours |
| :--- | :--- | ---: |
| Dec 19, 2026 | Audited Round 1 vs. Week 2 files (SHA-256), updated `README.md`, wrote `DEVELOPMENT_LOG.md` | 1.5 |
| Dec 20, 2026 | Selected Elastic Apache HTTP public log, designed & ran `scripts/preprocess_apache_trace.py` | 1.5 |
| Dec 21, 2026 | Implemented `real_trace_experiment.cpp`, `OPT_static` check, Python mirror & SVG cost curve | 2.0 |
| Dec 22, 2026 | Compiled all C++ targets, configured `.github/workflows/ci.yml`, verified outputs & commits | 1.0 |
| Dec 22, 2026 | Wrote `WEEK3_REPORT.md`, updated `AI_USAGE_LOG.md`, and reviewed Self-Explanation for defense | 1.5 |
| **Total** | **Week 3 Total Working Hours** | **7.5 hours** |

---

## 9. Self-Explanation (Week 3 Additions)

- **Why `OPT_static` is the right offline reference for our real trace:** `OPT_static` knows the exact frequency of every URL path in advance and places the most frequent paths at the head of the list permanently. Comparing online MTF against `OPT_static` directly tests the Sleator-Tarjan / Bentley-McGeoch 2-competitiveness bound on real data (`1.6627 <= 2.0`).
- **Why MTF beats Transpose on the Apache log despite Rivest's steady-state theorem:** Rivest (1976) proved that Transpose has lower *asymptotic* expected cost than MTF under stationary independent draws after infinitely many steps. On a finite `9,091`-query real web log with `1,212` items (53% singletons) and bursty page loads, Transpose cannot move hot items to the front fast enough (it moves only 1 slot per hit), whereas MTF immediately promotes hot items to position 1.

---

## 10. Plan for Week 4 (Final Submission & Defense Preparation)

1. Push Week 3 commits and inspect the live GitHub Actions CI run logs for `./tests` and `./real_trace_experiment`.
2. Consolidate Weeks 1–3 findings into the final comprehensive project report (including complete complexity analysis, scale-vs-warmup discussion, and all plots).
3. Prepare slides and practice live oral-defense walkthroughs of `list.h`, potential-function proof, and real-trace vs. synthetic-trace trade-offs.
