WEEK 4 REPORT (FINAL): SELF-ORGANIZING SEARCH LISTS

- Student: Trần Nguyễn Bảo Trung
- Student ID: 25110070
- Course: Data Structures and Algorithms (DASA240179E_01FIE) — HCMUTE
- Supervisor (GVHD): Huỳnh Xuân Phụng
- GitHub Repository: https://github.com/tranbaotrung/self-organizing-search-lists
- Round 1 Source Repository: https://github.com/khanggia1122-bot/Self-Organizing-Search-Lists- (MSSV: 25110029)

1. Summary of Week 4 & Response to Supervisor Feedback

In Week 4 (the final week before review and council defense), I followed Section 10 of my Week 3 plan and addressed all three points from the supervisor's Week 3 review:
- Final consolidated report matching every topic deliverable: Created FINAL_REPORT.md consolidating Weeks 1–4 (problem restatement, Round 1 continuation and SHA-256 attribution, doubly linked list design, complete complexity and potential-function amortized analysis, stationary/uniform/cyclic/long-run/synthetic-trace/real-trace/scale experiments, scale-vs-warmup discussion, hand-trace and 35/35 test evidence, references, and AI usage log).
- Updated Self-Explanation for all 5 requirements: Replaced the outdated Week 2 draft wording in SELF_EXPLANATION.md so that Requirement 4 reflects the real public Apache HTTP trace (n = 1,212, q = 9,091) and Requirement 5 includes the complete scale-vs-warmup analysis.
- Oral and live-defense readiness: Created DEFENSE_SLIDES.md (12-slide presentation structure) and ORAL_DEFENSE_GUIDE.md (line-by-line pointer walkthrough of list.h, 5-step whiteboard potential-function proof cheat sheet, and Q&A bank for reviewer and council questions).
- Complete commit history including minor commits: Recorded commit 2c371a8 (Update title formatting in README.md, Dec 22, 2026) in FINAL_REPORT.md, DEVELOPMENT_LOG.md, and Section 6 below.
- Dated development log & transparent workflow: Updated DEVELOPMENT_LOG.md with dated working entries across Dec 29–31, 2026 and committed Week 4 deliverables in logical incremental commits. Note honestly that the final Git commits were finalized on Dec 31, 2026 after reviewing and drafting across Dec 29–31.

2. Consolidated Empirical Findings Across All Five Requirements

- Requirement 1 (Skewed 80/20 & Uniform, n = 1,000, q = 200,000, experiment.cpp):
  - Skewed 80/20: Static 502.24 | MTF 236.51 (-52.91%, matches Rivest theory 235.79) | Transpose 334.58 (-33.38%, last half 264.15).
  - Uniform: Static 501.29 | MTF 501.53 | Transpose 501.27 (all match theory (n+1)/2 = 500.50).
  - Adversarial cyclic (1..n repeated): Static 500.50 | Transpose 500.60 | MTF 997.50 (last half 1000.00 = 2x Static, tight worst case).
  - Long-run skewed 80/20 (q = 2,000,000): Static 502.35 | MTF 235.55 (last half 235.44) | Transpose 213.85 (last half 200.29), confirming Rivest's (1976) steady-state crossover.
- Requirement 2 (Amortized Analysis):
  - Inversion potential Phi between MTF and OPT proves Cost(MTF) <= 2 * Cost(OPT) via telescoping sum (Delta Phi <= k - 1 - 2v, amortized cost <= 2j - 1).
  - Under the same potential, Transpose changes Phi by at most +/-1 per adjacent swap, which cannot cancel Theta(n) search cost (e.g., alternating requests to the last two elements yield Omega(n) competitive ratio).
- Requirement 3 (Research & Quantitative Claim Verification):
  - Verified Sleator & Tarjan (1985) / Bentley & McGeoch (1985) 2-competitive bound on real web traffic: MTF / OPT_static = 210.162 / 126.399 = 1.6627 <= 2.0000 (PASS), whereas Transpose / OPT_static = 3.9031.
  - Verified Rivest (1976) stationary steady-state theorem at q = 2,000,000 (Transpose 200.29 < MTF 235.44).
  - Cited Knuth (TAOCP Vol. 3, Sec. 6.1), Sleator & Tarjan (1985), Bentley & McGeoch (1985), Rivest (1976), Albers & Westbrook (1998), and Bisong & Oommen (2020).
- Requirement 4 (Real Public Trace & Learned Cost Curve):
  - Elastic Examples Apache HTTP Access Log (Apache 2.0; PII stripped, GET 200 filtered, n = 1,212, q = 9,091, 52.97% singletons, top 20% = 83.38% of traffic): Static 620.576, MTF 210.162 (-66.13%, 240.477 -> 211.028), Transpose 493.354 (-20.50%, 603.750 -> 389.768), OPT_static 126.399. Plot: real_trace_cost_over_time.svg.
  - 4-phase shifting synthetic trace (n = 1,000, q = 200,000): Static 502.689, MTF 237.736, Transpose 487.622. Plot: trace_cost_over_time.png.
- Requirement 5 (Scale & Warmup Discussion, n = 1k / 10k / 100k, q = 20,000):
  - n = 1,000 (80.0 hits/hot key): Static 507.524 | MTF 243.028 (-52.1%) | Transpose 485.184 (-4.4%).
  - n = 10,000 (8.0 hits/hot key): Static 5,043.849 | MTF 2,668.275 (-47.1%) | Transpose 5,041.589 (-0.04%).
  - n = 100,000 (0.8 hits/hot key): Static 50,131.758 | MTF 41,714.049 (-16.8%) | Transpose 50,131.535 (-0.00%).
  - Winning strategy persistence: MTF wins at every scale. Transpose stalls at large n because promoting an item from rank n/2 to rank 1 requires ~n/2 hits. At n = 100,000 with q = 20,000, the 20,000 hot keys average only 0.8 hits each (transient warmup regime, not steady state), explaining why MTF's relative gain narrows to -16.8% while still decisively outperforming Transpose (0.00%).

3. Deliverable Checklist (All Complete in Repository)

- Source code with build/run instructions: list.h, workload.h, theory.h, experiment.cpp, tests.cpp, trace_experiment.cpp, scale_experiment.cpp, real_trace_experiment.cpp, scripts/, README.md.
- Comprehensive final report: FINAL_REPORT.md.
- Self-Explanation for all 5 requirements: SELF_EXPLANATION.md (updated for Week 4).
- Hand-traceable example & 35/35 test evidence: HAND_TRACE.md, test_results.txt, .github/workflows/ci.yml.
- All plots & CSV data: real_trace_cost_over_time.svg, trace_cost_over_time.png, scale_results.png, and all CSV/TXT outputs.
- Oral/live defense preparation: DEFENSE_SLIDES.md and ORAL_DEFENSE_GUIDE.md.
- Complete attribution, development log, and AI usage log: README.md, DEVELOPMENT_LOG.md, AI_USAGE_LOG.md.

4. Build & CI Verification

All 5 C++11 targets (tests.cpp, experiment.cpp, trace_experiment.cpp, scale_experiment.cpp, real_trace_experiment.cpp) compile cleanly locally with g++ -std=c++11 -O2 -Wall -Wextra (0 warnings, 0 errors), and GitHub Actions CI (.github/workflows/ci.yml) compiles and executes ./tests (35/35 passed) and ./real_trace_experiment on ubuntu-latest upon pushing Week 4 commits.

5. Complete Git Commit History (Including Minor Commits)

- fa982eb (2026-12-15): Initial commit
- 2458081 (2026-12-15): Add files via upload (Week 2 batch upload)
- d80a7f7 (2026-12-22): docs: add per-file Round 1 vs Week 2 attribution in README and DEVELOPMENT_LOG
- a481509 (2026-12-22): data: add Apache HTTP public trace preprocessing script and anonymized query trace
- e664178 (2026-12-22): feat: add real-trace C++ experiment, OPT_static verification, and learned cost curve plot
- 24f659a (2026-12-22): ci: add GitHub Actions workflow to compile and run tests and experiments
- 0b6b719 (2026-12-22): docs: add Week 3 report with working hours and updated AI usage log
- 2c371a8 (2026-12-22): Update title formatting in README.md (minor README title fix via GitHub)
- Week 4 commits (2026-12-31): incremental commits for SELF_EXPLANATION.md + FINAL_REPORT.md, DEFENSE_SLIDES.md + ORAL_DEFENSE_GUIDE.md, and WEEK4_REPORT.md + updated README.md / DEVELOPMENT_LOG.md / AI_USAGE_LOG.md.

6. Student Working Hours (Week 4)

- Dec 29, 2026 (2.0 hours): Reviewed all Weeks 1–3 supervisor feedback, audited deliverables against Topic 910 brief, and cross-checked all experimental outputs.
- Dec 30, 2026 (2.5 hours): Updated SELF_EXPLANATION.md, drafted FINAL_REPORT.md (including scale-vs-warmup and full complexity analysis), and prepared DEFENSE_SLIDES.md and ORAL_DEFENSE_GUIDE.md.
- Dec 31, 2026 (2.0 hours): Synced repo with commit 2c371a8, updated README.md, DEVELOPMENT_LOG.md, AI_USAGE_LOG.md, wrote WEEK4_REPORT.md, verified C++ compilation, and rehearsed live list.h and potential-function walkthroughs.
- Total Week 4 Working Hours: 6.5 hours (Total Final-Round Effort across Weeks 1–4: ~26.0 hours).
