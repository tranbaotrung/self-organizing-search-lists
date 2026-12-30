# AI Usage Log — Weeks 1, 2, and 3

## Week 1–2 Entry
- **Tool:** ChatGPT (model label: GPT-6)
- **Tasks assisted:**
  - Interpreting the assignment and supervisor feedback.
  - Reviewing the inherited Round 1 C++ source files (`experiment.cpp`, `list.h`, `tests.cpp`, `theory.h`, `workload.h`).
  - Explaining Static, Move-To-Front, Transpose, workload models, and potential-function amortized analysis.
  - Helping design the hand-trace, edge-case documentation, synthetic trace (`trace_experiment.cpp`), preliminary scale experiment (`scale_experiment.cpp`), plots, and Week 2 report.
- **Student review:** Inspected all source files, verified Round 1 continuity with MSSV `25110029`, and published the repository at `https://github.com/tranbaotrung/self-organizing-search-lists`.

---

## Week 3 Entry (Dec 18 – Dec 22, 2026)
- **Tool:** Antigravity AI Coding Assistant (Gemini model)
- **Tasks assisted:**
  - Auditing the current repository against the Round 1 repository (`khanggia1122-bot/Self-Organizing-Search-Lists-`) via SHA-256 hashes to produce an exact per-file attribution table in `README.md` and `DEVELOPMENT_LOG.md`.
  - Selecting a public, Apache-2.0-licensed web access log (`elastic/examples` Apache HTTP access logs) and writing `scripts/preprocess_apache_trace.py` to strip client IPs/PII, filter `GET 200` requests, and convert URL paths into anonymized integer keys.
  - Implementing `real_trace_experiment.cpp` (including offline `OPT_static` comparison and Sleator-Tarjan competitive-ratio check) and `scripts/run_and_plot_real_trace.py` (exact 64-bit xorshift64* mirror + SVG chart generator).
  - Adding `.github/workflows/ci.yml` for reproducible Linux compilation and test execution on GitHub Actions.
  - Organizing incremental Git commits and drafting `WEEK3_REPORT.md` with working hours and Week 1–3 continuity.
- **Representative prompts (summarized):**
  1. "Summarize my submitted and unsubmitted assignments on `projects-fit.hcmute.edu.vn` for Topic 910 and extract the supervisor's Week 2 feedback."
  2. "Help me complete Week 3 so that it meets all 5 supervisor action items, maintains continuity from Weeks 1–2, uses a real public access trace with documented preprocessing, and uses incremental commits."
- **Student review and responsibility:**
  - I reviewed the SHA-256 per-file attribution against Round 1, verified the preprocessing rules and privacy-safe filtering (`apache_logs_raw.txt` excluded from Git), confirmed that all 5 C++ targets compile cleanly with `g++ -std=c++11 -O2 -Wall -Wextra`, checked the `MTF / OPT_static = 1.6627 <= 2.0` empirical result and SVG cost curve, verified my working hours (7.5 hours), and will review and push the local incremental commits to GitHub and inspect the live GitHub Actions CI run.

---

## Week 4 Entry (Dec 29 – Dec 31, 2026)
- **Tool:** Antigravity AI Coding Assistant (Gemini model)
- **Tasks assisted:**
  - Reading the Topic 910 brief, Weeks 1–3 submitted reports, and supervisor feedback from `projects-fit.hcmute.edu.vn`.
  - Syncing local `main` with `origin/main` (including minor commit `2c371a8`), updating `SELF_EXPLANATION.md` to reflect the real Apache trace and scale-vs-warmup analysis.
  - Consolidating all Weeks 1–3 findings, complexity formulas, potential-function proofs, empirical tables, and references into `FINAL_REPORT.md`.
  - Structuring oral defense materials (`DEFENSE_SLIDES.md` and `ORAL_DEFENSE_GUIDE.md`) covering live `list.h` pointer walkthroughs, whiteboard potential-function proof steps, and reviewer Q&A.
  - Updating `README.md`, `DEVELOPMENT_LOG.md` (with dated entries and `2c371a8`), `AI_USAGE_LOG.md`, and drafting `WEEK4_REPORT.md`.
- **Representative prompts (summarized):**
  1. "Read all topic requirements, my submitted Weeks 1–3 reports, and the supervisor's comments on `projects-fit.hcmute.edu.vn/?view=student-mytopic&topic=910` to help me complete Week 4."
- **Student review and responsibility:**
  - I reviewed every number in `FINAL_REPORT.md` and `WEEK4_REPORT.md` against the repository's actual output files (`experiment_output.txt`, `real_trace_output.txt`, `trace_output.txt`, `scale_output.txt`, `test_results.txt`), verified that commit `2c371a8` and my dated working hours are accurately recorded, rehearsed the `list.h` code walkthrough and potential-function proof in `ORAL_DEFENSE_GUIDE.md`, and take full responsibility for explaining all code, proofs, and empirical conclusions during the oral defense.
