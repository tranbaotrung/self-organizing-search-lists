# Development Log — Self-Organizing Search Lists

**Student:** Trần Nguyễn Bảo Trung (MSSV: `25110070`)  
**Course:** Data Structures and Algorithms (`DASA240179E_01FIE`)  
**Supervisor:** Huỳnh Xuân Phụng

This log records the chronological progression of the codebase from Round 1 through the Final Round (Weeks 1–4), including explicit separation of inherited files versus new work and dated working entries.

---

## Round 1 — Inherited Starting Point (MSSV `25110029`, Tran Gia Khang)

- **Source repository:** https://github.com/khanggia1122-bot/Self-Organizing-Search-Lists-
- **Files inherited:**
  - `list.h`: Doubly linked list base class `LinearList` with `StaticList`, `MoveToFrontList`, and `TransposeList`.
  - `workload.h`: Deterministic `Rng` (64-bit xorshift64*) and workload generators (shuffled keys, 80/20 skewed, uniform, cyclic).
  - `theory.h`: Expected-comparison theoretical formulas.
  - `experiment.cpp`: Baseline benchmark for skewed 80/20 and uniform workloads (`n = 1,000`, `q = 200,000`).
  - `tests.cpp`: 35-test verification suite covering hand-traceable example, edge cases, skewed/uniform workloads, and workload generator checks.

---

## Week 1 (Dec 4 – Dec 8, 2026) — Baseline Evaluation

- Continued Round 1 codebase with permission from MSSV `25110029`.
- Evaluated Static, Move-To-Front, and Transpose on skewed 80/20 (`502.24` vs `236.51` vs `334.58`) and uniform (`501.29` vs `501.53` vs `501.27`) workloads.
- Submitted `week1_self_organizing_search_lists.zip` and Week 1 report on Dec 8, 2026.
- **Supervisor feedback:** Numbers verified; required public repository link, verifiable test output, hand-trace, edge cases, cost-over-time plot, potential-function amortized analysis, scale/trace plan, Self-Explanation, and Round 1 continuity clarification.

---

## Week 2 (Dec 11 – Dec 15, 2026) — Documentation, Synthetic Trace, and Preliminary Scale

- Published repository at https://github.com/tranbaotrung/self-organizing-search-lists (note: Week 2 files were initially uploaded in two batch commits on Dec 15, 2026: `fa982eb` and `2458081`).
- **Code changes by `25110070`:**
  - `list.h`: Added `appendUnique(int key)` for fast unique-key initialization.
  - `trace_experiment.cpp`: Implemented 4-phase shifting synthetic access trace (`n = 1,000`, `q = 200,000`).
  - `scale_experiment.cpp`: Implemented preliminary scale experiment (`n = 1,000 / 10,000 / 100,000`, `q = 20,000`).
- **Artifacts added by `25110070`:** `HAND_TRACE.md`, `SCALE_AND_TRACE_PLAN.md`, `SELF_EXPLANATION.md`, `WEEK2_REPORT.md`, `AI_USAGE_LOG.md`, CSV outputs, PNG plots, and `test_results.txt`.
- **Supervisor feedback (approved with Week 3 action items):**
  1. Document exact per-file Round 1 vs. Week 2 ownership in `README.md` + development log.
  2. Stop bulk-uploading; make incremental, descriptive commits within the week from Week 3 onward.
  3. Record student working hours in the report.
  4. Document source, query conversion, and preprocessing when introducing a public access trace.
  5. Re-run tests and retain terminal output as evidence.

---

## Week 3 (Dec 18 – Dec 22, 2026) — Public Access Trace, Competitive-Ratio Verification, CI, and Incremental Git Workflow

All Week 3 changes are committed incrementally in logical steps (no bulk upload):

1. **Per-file attribution & development log:** Audited every file in the repository via SHA-256 against the Round 1 repository (`khanggia1122-bot/Self-Organizing-Search-Lists-`), updated `README.md` with the exact attribution table, and created `DEVELOPMENT_LOG.md`.
2. **Public access trace pipeline:** Acquired the public **Elastic Examples Apache HTTP Access Log** (Apache 2.0 License, 10,000 raw requests). Implemented `scripts/preprocess_apache_trace.py` to strip PII (client IPs, referrers, User-Agent), filter to `GET 200` requests (`q = 9,091`), normalize URLs, and map unique paths (`n = 1,212`) to anonymized integer keys (`data/apache_trace_queries.txt`). Excluded the raw log via `.gitignore`.
3. **Real-trace experiment & Sleator-Tarjan verification:** Implemented `real_trace_experiment.cpp` (plus exact Python mirror and SVG plotter `scripts/run_and_plot_real_trace.py`) comparing Static (`620.576`), MTF (`210.162`, `-66.13%`), Transpose (`493.354`, `-20.50%`), and offline `OPT_static` (`126.399`). Verified `MTF / OPT_static = 1.6627 <= 2.0` and generated `real_trace_cost_over_time.svg`.
4. **Build & CI verification:** Compiled all 5 C++ targets (`tests.cpp`, `experiment.cpp`, `trace_experiment.cpp`, `scale_experiment.cpp`, `real_trace_experiment.cpp`) locally with `g++ -std=c++11 -O2 -Wall -Wextra` (0 errors, 0 warnings). Added `.github/workflows/ci.yml` so GitHub Actions executes `./tests` and `./real_trace_experiment` on `ubuntu-latest` on every push (providing public Linux terminal logs even when Windows Smart App Control blocks unsigned local `.exe` binaries).
5. **Week 3 Report & AI Usage Log:** Completed `WEEK3_REPORT.md` (including working hours breakdown and Week 1–3 continuity) and updated `AI_USAGE_LOG.md`.

6. **Minor follow-up commit (`2c371a8`, Dec 22, 2026 10:33 +07:00):** Fixed title formatting in `README.md` directly on GitHub after pushing the 5 Week 3 commits (`d80a7f7`, `a481509`, `e664178`, `24f659a`, `0b6b719`).
- **Supervisor feedback (approved with Week 4 guidance):**
  1. Finalize the comprehensive final project report matching all topic deliverables and prepare for oral defense (following Section 10 of `WEEK3_REPORT.md`).
  2. Record even minor commits such as `2c371a8` in the report for a complete history.
  3. Record working dates in `DEVELOPMENT_LOG.md` and commit/push steadily rather than batching everything at a single timestamp.

---

## Week 4 (Dec 29 – Dec 31, 2026) — Final Report Consolidation & Oral Defense Readiness

- **Dec 29, 2026 (2.0 hours):** Reviewed all supervisor comments across Weeks 1–3, audited every deliverable against the Topic 910 brief, and verified all numerical results across `experiment_output.txt`, `real_trace_output.txt`, `trace_output.txt`, and `scale_output.txt`.
- **Dec 30, 2026 (2.5 hours):** Drafted the consolidated final report structure (`FINAL_REPORT.md`), updated `SELF_EXPLANATION.md` to replace the outdated Week 2 synthetic-only note with Week 3–4 real-trace and scale-vs-warmup analysis, and prepared the oral defense slide deck outline (`DEFENSE_SLIDES.md`) and live walkthrough/Q&A guide (`ORAL_DEFENSE_GUIDE.md`).
- **Dec 31, 2026 (2.0 hours):** Synced local `main` with `origin/main` (`2c371a8`), finalized `SELF_EXPLANATION.md`, `FINAL_REPORT.md`, `DEFENSE_SLIDES.md`, `ORAL_DEFENSE_GUIDE.md`, `WEEK4_REPORT.md`, `README.md`, `DEVELOPMENT_LOG.md`, and `AI_USAGE_LOG.md`, re-verified compilation of all 5 C++ targets (`-std=c++11 -O2 -Wall -Wextra`), and committed changes incrementally for GitHub Actions CI verification.
