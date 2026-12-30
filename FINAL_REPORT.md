# Final Project Report: Self-Organizing Search Lists

- **Topic:** 910 — Self-Organizing Search Lists (Final Round — Advanced Level)
- **Student:** Trần Nguyễn Bảo Trung
- **Student ID (MSSV):** `25110070`
- **Course:** Data Structures and Algorithms (`DASA240179E_01FIE`) — HCMUTE
- **Supervisor (GVHD):** Huỳnh Xuân Phụng
- **GitHub Repository:** https://github.com/tranbaotrung/self-organizing-search-lists
- **Round 1 Starting-Point Repository:** https://github.com/khanggia1122-bot/Self-Organizing-Search-Lists- (MSSV: `25110029`, Tran Gia Khang)
- **Reference:** D. E. Knuth, *The Art of Computer Programming (TAOCP)*, Vol. 3, Section 6.1 — Sequential Searching and Self-Organizing Lists.

---

## 1. Problem Restatement & Objectives

Sequential search on an unordered linked list of $n$ distinct keys takes $\Theta(n)$ comparisons per search in the worst case and $(n+1)/2$ comparisons on average under uniform random queries. When real-world access patterns are skewed or exhibit temporal locality, a **self-organizing list** dynamically reorders its nodes on each successful search so frequently or recently accessed keys migrate toward the head—reducing average search cost without maintaining extra search trees or hash tables.

The Final Round transforms the Round 1 prototype into a complete theoretical and empirical study addressing five mandatory requirements:
1. **Core Implementation & Workloads:** Implement and compare **Static** (unordered baseline), **Move-To-Front (MTF)**, and **Transpose** under skewed (80/20) and uniform workloads.
2. **Amortized & Complexity Analysis:** Present the potential-function amortized argument for MTF and Transpose and verify the bounds empirically.
3. **Research & Quantitative Verification:** Review classical and modern literature (Sleator & Tarjan 1985, Rivest 1976, Knuth TAOCP 6.1, Bisong & Oommen 2020) and empirically verify quantitative claims on our own workloads.
4. **Real Access Trace & Learning Curve:** Evaluate all strategies on a real public web-server access log (plus a phase-shifting synthetic trace) and plot average search cost over time.
5. **Scalability (`n = 1,000 / 10,000 / 100,000`):** Measure performance across three orders of magnitude and analyze whether the winning strategy persists and why.

---

## 2. First-Round Continuation Summary & Per-File Attribution

This project continues the Round 1 codebase created by **Tran Gia Khang (MSSV `25110029`)**, used with explicit permission from the public Round 1 repository (`khanggia1122-bot/Self-Organizing-Search-Lists-`). Every file in this repository was audited via **SHA-256** against the Round 1 repository to guarantee transparent attribution:

| File / Path | Origin | Contribution / Audit Status |
| :--- | :--- | :--- |
| `experiment.cpp`, `tests.cpp`, `theory.h`, `workload.h` | Round 1 (`25110029`) | Unmodified (byte-for-byte SHA-256 identical to Round 1) |
| `list.h` | Round 1 (`25110029`) + Week 2 (`25110070`) | Modified in Week 2: added `appendUnique(int key)` (11 lines) for $O(1)$ initialization of known-unique keys |
| `trace_experiment.cpp`, `scale_experiment.cpp` | Week 2 (`25110070`) | Added 4-phase synthetic trace and multi-scale (`1k/10k/100k`) benchmarks |
| `HAND_TRACE.md`, `SCALE_AND_TRACE_PLAN.md`, `WEEK1_SUPPLEMENT.md`, `WEEK2_REPORT.md`, `REPOSITORY_SETUP.md`, `run_all.*`, Week 2 CSV/PNG/TXT outputs | Week 2 (`25110070`) | Added hand-trace verification, edge-case documentation, plots, and Week 2 report |
| `scripts/preprocess_apache_trace.py`, `data/apache_trace_queries.txt`, `data/apache_trace_metadata.txt` | Week 3 (`25110070`) | Added privacy-safe Apache HTTP public log preprocessing pipeline (`n = 1,212`, `q = 9,091`) |
| `real_trace_experiment.cpp`, `scripts/run_and_plot_real_trace.py`, `real_trace_cost_over_time.csv`, `real_trace_output.txt`, `real_trace_cost_over_time.svg` | Week 3 (`25110070`) | Added real-trace C++ experiment, offline `OPT_static` 2-competitive check, and SVG learned cost curve |
| `.github/workflows/ci.yml` | Week 3 (`25110070`) | Added GitHub Actions CI for automated compilation and execution of tests and real-trace experiment |
| `FINAL_REPORT.md`, `DEFENSE_SLIDES.md`, `ORAL_DEFENSE_GUIDE.md`, `WEEK4_REPORT.md` | Week 4 (`25110070`) | Added comprehensive final report, oral defense slides/guide, and Week 4 report |
| `README.md`, `DEVELOPMENT_LOG.md`, `SELF_EXPLANATION.md`, `AI_USAGE_LOG.md` | Weeks 2–4 (`25110070`) | Iteratively updated with attribution, working dates, final self-explanation, and full AI log |

---

## 3. System & Algorithm Design

### 3.1 Data Structure (`list.h`)
All three strategies inherit from an abstract doubly linked list base class `LinearList`:
- **Node layout:** `struct Node { int key; Node* prev; Node* next; };`
- **Search template method (`search(int key, int& comparisons)`):**
  1. Calls `findNode(key, comparisons)`, scanning linearly from `head` and incrementing `comparisons` on each key comparison.
  2. Updates `totalComparisons` and `totalSearches`.
  3. On a hit, invokes the virtual hook `onHit(Node* node)`:
     - **`StaticList::onHit`:** No-op ($O(1)$).
     - **`MoveToFrontList::onHit`:** If `node != head`, calls `unlink(node)` followed by `pushFront(node)` ($O(1)$ pointer rewiring).
     - **`TransposeList::onHit`:** If `node->prev != nullptr`, swaps `node` with `p = node->prev` by updating at most 6 pointers (`pp->next`, `node->prev`, `node->next`, `p->prev`, `p->next`, `nn->prev`) plus `head`/`tail` boundary updates ($O(1)$).
- **Initialization & Verification Helpers:** `appendUnique(int key)` appends in $O(1)$ without duplicate scanning during large benchmark setup (`n = 100,000`), and `isLinkConsistent()` verifies bidirectional link integrity (`prev`/`next`, `tail`, and `count`) in tests.

### 3.2 Deterministic Workload Generation (`workload.h`)
To guarantee fair, reproducible comparisons across strategies, `workload.h` uses a deterministic 64-bit `xorshift64*` PRNG (`Rng`). Within each experiment, all strategies start with the exact same shuffled key list and execute the exact same sequence of queries.

---

## 4. Complexity & Amortized Analysis

### 4.1 Per-Operation Time and Space Complexity

| Operation | Static | Move-To-Front (MTF) | Transpose |
| :--- | :--- | :--- | :--- |
| Search (worst / best) | $O(n)$ / $O(1)$ | $O(n)$ / $O(1)$ | $O(n)$ / $O(1)$ |
| Reorganization on hit (`onHit`) | $O(1)$ (0 swaps) | $O(1)$ (unlink + pushFront) | $O(1)$ (1 adjacent swap) |
| `insert(key)` (with duplicate check) | $O(n)$ | $O(n)$ | $O(n)$ |
| `appendUnique(key)` | $O(1)$ | $O(1)$ | $O(1)$ |
| `remove(key)` | $O(n)$ | $O(n)$ | $O(n)$ |
| Space complexity | $O(n)$ | $O(n)$ | $O(n)$ |

### 4.2 Expected Comparisons per Search (Stationary Workloads, `theory.h`)
For a list of $n$ keys with stationary independent access probabilities $p_1, p_2, \dots, p_n$:
1. **Static (random initial order):**
   $$E[C_{\text{Static}}] = \frac{n + 1}{2}$$
   For $n = 1,000$: $E[C_{\text{Static}}] = 500.50$.
2. **Offline Optimal Static (`OPT_static`, sorted in descending order of $p_i$):**
   $$E[C_{\text{OPT\_static}}] = \sum_{i=1}^{n} i \cdot p_{(i)}$$
   For $n = 1,000$ with $h = 200$ hot keys ($p_{\text{hot}} = 0.8/200 = 0.004$) and $c = 800$ cold keys ($p_{\text{cold}} = 0.2/800 = 0.00025$): $E[C_{\text{OPT\_static}}] = 200.50$.
3. **Move-To-Front (Rivest 1976 / TAOCP 6.1):**
   $$E[C_{\text{MTF}}] = 1 + 2 \sum_{1 \le i < j \le n} \frac{p_i p_j}{p_i + p_j}$$
   For our 80/20 two-tier distribution ($h = 200$, $c = 800$):
   $$E[C_{\text{MTF}}] = 1 + \frac{h(h-1)}{2}p_{\text{hot}} + \frac{c(c-1)}{2}p_{\text{cold}} + \frac{2 h c \, p_{\text{hot}} p_{\text{cold}}}{p_{\text{hot}} + p_{\text{cold}}} = 235.79$$
4. **Transpose (Rivest 1976):** Under stationary independent probabilities, Rivest proved that in steady state:
   $$E[C_{\text{OPT\_static}}] \le E[C_{\text{Transpose}}] \le E[C_{\text{MTF}}]$$
   with strict inequality whenever access probabilities are not all equal ($n \ge 3$).
5. **Uniform Workload ($p_i = 1/n$):** All three strategies have identical expected cost $(n+1)/2 = 500.50$.

### 4.3 Amortized Analysis via Potential Functions (Sleator & Tarjan 1985)

#### Move-To-Front (2-Competitiveness Proof)
Compare MTF's list against an arbitrary offline list-update algorithm `OPT` serving the same request sequence $\sigma = (r_1, \dots, r_m)$ from the same initial order.
- **Potential function:** Define $\Phi_t$ as the number of **inversions** between MTF's list and OPT's list after request $t$: pairs $(x, y)$ where $x$ precedes $y$ in MTF but $y$ precedes $x$ in OPT. Clearly $\Phi_t \ge 0$ for all $t$, and $\Phi_0 = 0$.
- **Amortized cost of request $r_t$:** Let $k$ be the rank of $r_t$ in MTF and $j$ be its rank in OPT. Let $v$ be the number of items preceding $r_t$ in MTF that *follow* $r_t$ in OPT (inverted pairs), and let $u = k - 1 - v$ be the number of items preceding $r_t$ in *both* lists.
  - Because every item in the $u$ group precedes $r_t$ in OPT, we have $u \le j - 1$, i.e., $k - v \le j$.
  - Moving $r_t$ to the front in MTF removes all $v$ inversions and creates at most $u = k - 1 - v$ new inversions:
    $$\Delta\Phi_{\text{MTF}} \le (k - 1 - v) - v = k - 1 - 2v$$
  - Thus MTF's amortized access cost is:
    $$\hat{c}_t = k + \Delta\Phi_{\text{MTF}} \le 2(k - v) - 1 \le 2j - 1$$
  - If OPT performs $t_{\text{paid}}$ paid adjacent swaps (each costing $1$ in the standard list-update model), each swap increases $\Phi$ by at most $1$, adding at most $t_{\text{paid}}$ to $\Delta\Phi$.
- **Telescoping sum:** Summing over all $m$ requests gives:
  $$\sum_{t=1}^{m} c_t(\text{MTF}) + \Phi_m - \Phi_0 \le \sum_{t=1}^{m} (2j_t - 1 + t_{\text{paid}, t}) \le 2 \cdot \text{Cost}(\text{OPT})$$
  Since $\Phi_0 = 0$ and $\Phi_m \ge 0$, $\text{Cost}(\text{MTF}) \le 2 \cdot \text{Cost}(\text{OPT})$.

*Cost-model note:* Against `OPT_static` (which performs zero swaps after initial optimal ordering), the comparison-only model directly satisfies $\text{Comparisons}(\text{MTF}) \le 2 \cdot \text{Comparisons}(\text{OPT\_static})$ (Bentley & McGeoch 1985; Sleator & Tarjan 1985).

#### Transpose (Why the Potential Proof Does Not Yield a Constant Competitive Ratio)
Using the same inversion potential $\Phi$, a single adjacent swap in Transpose changes $\Phi$ by at most $\pm 1$, which cannot cancel a $\Theta(n)$ search cost.
- **Adversarial counterexample:** Place two keys $a, b$ at positions $n-1$ and $n$, and request the alternating sequence $b, a, b, a, \dots$. Every request costs $n$ comparisons in Transpose because $a$ and $b$ merely swap back and forth at the tail. An offline algorithm can pay $O(n)$ once to move both to the front and serve all subsequent requests in $O(1)$, yielding an unbounded competitive ratio $\Omega(n)$.

---

## 5. Empirical Evaluation

### 5.1 Stationary Skewed (80/20), Uniform, Adversarial Cyclic, and Long-Run Workloads (`experiment.cpp`)
Configuration: `n = 1,000`, `hot = 200 (20%)`, `hot traffic = 80%`, `seed = 20261015`.

| Scenario | Queries | Static (Overall / Last Half) | MTF (Overall / Last Half) | Transpose (Overall / Last Half) | Theory Reference |
| :--- |---:|---:|---:|---:| :--- |
| **1. Skewed 80/20** | 200,000 | `502.24` / `501.56` | **`236.51`** / `236.46` (`-52.91%`) | `334.58` / `264.15` (`-33.38%`) | Static `500.50`, MTF `235.79`, OPT `200.50` |
| **2. Uniform** | 200,000 | `501.29` / `500.79` | `501.53` / `501.44` | `501.27` / `500.78` | All strategies: `500.50` |
| **3. Adversarial Cyclic** (`1..n` repeated) | 200,000 | **`500.50`** / `500.50` | `997.50` / `1000.00` (`2x Static`) | `500.60` / `500.65` | MTF worst-case $\approx n = 1000$ |
| **4. Long-Run Skewed 80/20** | 2,000,000 | `502.35` / `502.45` | `235.55` / `235.44` | **`213.85`** / **`200.29`** | Confirms Rivest (1976): Transpose < MTF in steady state |

**Key insights:**
- On stationary 80/20 at `200,000` queries, MTF converges rapidly right onto Rivest's theoretical value (`236.46` vs. `235.79`), whereas Transpose is still warming up (`334.58` overall, `264.15` last half).
- At `2,000,000` queries, Transpose completes its slow climb and overtakes MTF (`200.29` in the last half vs. MTF's `235.44`), empirically validating Rivest's (1976) steady-state theorem.
- On the adversarial cyclic sequence (`1, 2, ..., n, 1, 2, ...`), every item requested by MTF was just pushed to the tail by the preceding $n-1$ promotions, forcing `1000.00` comparisons per search—exactly $2\times$ Static's `500.50`.

### 5.2 Real Public Access Trace & Learned Cost Curve (`real_trace_experiment.cpp`)
- **Dataset:** Elastic Examples — Apache HTTP Access Logs (`semicomplete.com`, Apache 2.0 License, `https://github.com/elastic/examples/blob/master/Common%20Data%20Formats/apache_logs/apache_logs`).
- **Privacy-Safe Preprocessing (`scripts/preprocess_apache_trace.py`):** Strips client IPs, referrers, and User-Agent headers (raw log excluded via `.gitignore`); filters to `GET` requests with HTTP `200` (`9,091 / 10,000` lines); strips query strings and collapses slashes; maps unique URL paths in order of first appearance to integer keys `0..1211` (`data/apache_trace_queries.txt`).
- **Trace Statistics (`data/apache_trace_metadata.txt`):** `n = 1,212` unique resources, `q = 9,091` chronological queries, `642` singletons (`52.97%`), top 10% keys = `76.43%` of traffic, top 20% keys = `83.38%` of traffic. Top paths: `/favicon.ico` (789), `/` (572), `/style2.css` (532), `/reset.css` (528), `/images/jordan-80.png` (519).

| Strategy (`seed = 20261222`) | Overall Avg Comparisons | Reduction vs. Static | First 1,000 Queries | Last 1,000 Queries | Ratio vs. `OPT_static` |
| :--- |---:|---:|---:|---:|---:|
| **Static (random init)** | `620.576` | — | `617.649` | `616.599` | `4.9097` |
| **Move-To-Front (MTF)** | **`210.162`** | **`-66.13%`** | `240.477` | `211.028` | **`1.6627 <= 2.0` (PASS)** |
| **Transpose** | `493.354` | `-20.50%` | `603.750` | `389.768` | `3.9031` |
| **`OPT_static` (offline)** | `126.399` | `-79.63%` | `101.224` | `130.495` | `1.0000` |

**Learned Cost Curve Plot:** See [`real_trace_cost_over_time.svg`](real_trace_cost_over_time.svg) (data in `real_trace_cost_over_time.csv`, 250-query windows).
- **Why MTF excels on real traffic:** Real web traffic combines heavy skew (`83.38%` in top 20%) with strong **bursty temporal locality** (loading a page immediately requests HTML, CSS, favicon, and images together). MTF drops to `240.477` within the first 1,000 queries, whereas Transpose starts at `603.750` and only reaches `389.768` by the end of the trace.
- **Quantitative Research Claim Verified:** `MTF / OPT_static = 1.6627 <= 2.0000`, empirically verifying Sleator & Tarjan (1985) and Bentley & McGeoch (1985) on real server traffic, while `Transpose / OPT_static = 3.9031` confirms Transpose's lack of a 2-competitive guarantee.

### 5.3 Non-Stationary 4-Phase Synthetic Access Trace (`trace_experiment.cpp`)
Configuration: `n = 1,000`, `q = 200,000` (4 phases × 50,000 queries; the 20% hot set shifts completely at each phase boundary), 1,000-query windows.
- **Results:** Static `502.689`, **MTF `237.736`**, Transpose `487.622`.
- **Plot:** See [`trace_cost_over_time.png`](trace_cost_over_time.png) (`trace_cost_over_time.csv`).
- **Interpretation:** Whenever the hot set shifts, MTF spikes briefly for one window and immediately recovers to ~236 comparisons. Transpose cannot move the new hot items to the front before the next phase shift occurs, performing nearly as poorly as Static (`487.622` vs. `502.689`).

### 5.4 Scale Experiments & Scale-vs-Warmup Analysis (`scale_experiment.cpp`)
Configuration: Stationary 80/20 skew, `q = 20,000` queries per scale, `seed = 20261215`. Plot: [`scale_results.png`](scale_results.png) (`scale_results.csv`).

| Scale `n` | Hot Set Size (`0.2n`) | Expected Hits / Hot Key (`0.8q / 0.2n`) | Static | MTF | Transpose | Winning Strategy |
|---:|---:|---:|---:|---:|---:| :--- |
| **1,000** | 200 | `80.0` | `507.524` | **`243.028`** (`-52.1%`) | `485.184` (`-4.4%`) | **MTF** |
| **10,000** | 2,000 | `8.0` | `5,043.849` | **`2,668.275`** (`-47.1%`) | `5,041.589` (`-0.04%`) | **MTF** |
| **100,000** | 20,000 | `0.8` | `50,131.758` | **`41,714.049`** (`-16.8%`) | `50,131.535` (`-0.00%`) | **MTF** |

**Does the winning strategy persist across scales, and why?**
1. **Persistence:** **MTF wins at every scale (`1k`, `10k`, `100k`).**
2. **Why Transpose collapses at large `n`:** A hot item starting at expected rank $n/2$ needs $\approx n/2$ hits to reach the front under Transpose. Even at $n = 10,000$ ($n/2 = 5,000$), `8.0` hits per hot key moves each hot key forward by at most 8 positions out of 10,000—effectively zero improvement (`5,041.589` vs. `5,043.849`).
3. **Why MTF's relative gain narrows at `n = 100,000` (Warmup Effect):** At `n = 100,000`, the hot set has `20,000` keys sharing `16,000` hot queries (`0.8` hits/key). By the coupon-collector / Poisson coverage effect ($1 - e^{-0.8} \approx 55\%$), nearly half of the hot keys are never even queried once during the 20,000-query budget, and most queried hot keys are still paying their initial ~50,000-comparison cold miss. Thus `n = 100,000` at `q = 20,000` measures the **transient warmup phase** rather than steady state. Reaching steady state at `n = 100,000` would require $q \gg 10^6$ queries (and $O(nq)$ total time for linear scans). Even in this transient regime, MTF's instant promotion delivers a 16.8% reduction while Transpose delivers 0%.

---

## 6. Verification, Hand-Trace, Edge Cases & Reproducibility

### 6.1 Hand-Traceable Example (`HAND_TRACE.md`)
Initial list: `[1, 2, 3, 4, 5]`; Search sequence: `4, 4, 5, 2`.
- **Static:** `4 + 4 + 5 + 2 = 15` comparisons; final list `[1, 2, 3, 4, 5]`.
- **MTF:** `4 + 1 + 5 + 4 = 14` comparisons; final list `[2, 5, 4, 1, 3]`.
- **Transpose:** `4 + 3 + 5 + 3 = 15` comparisons; final list `[1, 2, 4, 5, 3]`.
All three totals and final states are verified automatically in `tests.cpp`.

### 6.2 Automated Test Suite & Edge Cases (`tests.cpp`, `test_results.txt`)
- **35 passed, 0 failed** covering:
  - Empty list search (`found = false`, `0` comparisons) and empty list removal.
  - Single-element list `[42]` search (`1` comparison, list unchanged).
  - Duplicate key insertion rejection (`insert` maintains unique keys).
  - Missing key search (`n` comparisons, list unchanged).
  - Deletion of head, tail, and middle nodes with `isLinkConsistent()` invariant checks.
  - Hand-trace exact comparison and state checks for all three strategies.
  - Adversarial cyclic access (`experiment.cpp` Scenario 3).

### 6.3 Build & CI Verification
All 5 C++11 targets compile cleanly with `-std=c++11 -O2 -Wall -Wextra` (0 warnings, 0 errors), and GitHub Actions CI (`.github/workflows/ci.yml`) automatically compiles and executes `./tests` (35/35 passed) and `./real_trace_experiment` on `ubuntu-latest` on every push to `main`.

---

## 7. Self-Explanation Summary

Detailed per-requirement self-explanations (Requirements 1–5) are maintained in [`SELF_EXPLANATION.md`](SELF_EXPLANATION.md) and reflected throughout Sections 4 and 5 above. In brief:
- **Req 1:** Shared `LinearList` + deterministic PRNG ensures fair comparison; MTF (`-52.91%`) and Transpose (`-33.38%`) beat Static on skewed 80/20, while all tie at ~500.5 on uniform.
- **Req 2:** Inversion potential $\Phi$ telescopes to prove MTF is 2-competitive; single adjacent swaps in Transpose change $\Phi$ by at most 1 and fail on alternating tail pairs.
- **Req 3:** Empirically verified Sleator-Tarjan (`MTF / OPT_static = 1.6627 <= 2.0` on Apache log) and Rivest's steady-state crossover (`Transpose 200.29 < MTF 235.44` at 2M queries).
- **Req 4:** Real Apache HTTP log (`n = 1,212`, `q = 9,091`) + 4-phase synthetic trace both show MTF adapting immediately while Transpose lags.
- **Req 5:** MTF persists as the winner across `n = 1k, 10k, 100k` under fixed query budgets because Transpose needs $\Omega(n)$ hits per hot key to reach the front.

---

## 8. Complete Git Commit History & Student Working Hours

### 8.1 Repository Commit History (`main`, including minor edits)
- `fa982eb` (2026-12-15) — `Initial commit`
- `2458081` (2026-12-15) — `Add files via upload` (Week 2 batch upload; documented in `DEVELOPMENT_LOG.md`)
- `d80a7f7` (2026-12-22) — `docs: add per-file Round 1 vs Week 2 attribution in README and DEVELOPMENT_LOG`
- `a481509` (2026-12-22) — `data: add Apache HTTP public trace preprocessing script and anonymized query trace`
- `e664178` (2026-12-22) — `feat: add real-trace C++ experiment, OPT_static verification, and learned cost curve plot`
- `24f659a` (2026-12-22) — `ci: add GitHub Actions workflow to compile and run tests and experiments`
- `0b6b719` (2026-12-22) — `docs: add Week 3 report with working hours and updated AI usage log`
- `2c371a8` (2026-12-22) — `Update title formatting in README.md` (minor formatting fix on GitHub)
- Week 4 commits (2026-12-31) — incremental commits for updated `SELF_EXPLANATION.md`, `FINAL_REPORT.md`, `DEFENSE_SLIDES.md` + `ORAL_DEFENSE_GUIDE.md`, and `WEEK4_REPORT.md` + updated logs/README (recorded in `DEVELOPMENT_LOG.md` and `WEEK4_REPORT.md`).

### 8.2 Student Working Hours Summary
- **Weeks 1–2 (Dec 4 – Dec 15, 2026):** ~12.0 hours (Round 1 handoff & verification, baseline skewed/uniform runs, `appendUnique`, synthetic trace & scale experiments, hand-trace, plots, Week 1–2 reports).
- **Week 3 (Dec 19 – Dec 22, 2026):** 7.5 hours (SHA-256 attribution audit, Apache HTTP log preprocessing, `real_trace_experiment.cpp`, `OPT_static` check, GitHub Actions CI, Week 3 report).
- **Week 4 (Dec 29 – Dec 31, 2026):** 6.5 hours (Updating `SELF_EXPLANATION.md`, consolidating `FINAL_REPORT.md` with scale-vs-warmup and full complexity analysis, preparing `DEFENSE_SLIDES.md` and `ORAL_DEFENSE_GUIDE.md`, rehearsing live code & proof walkthroughs, updating logs and `WEEK4_REPORT.md`).
- **Total Final-Round Effort:** ~26.0 hours.

---

## 9. Research References

1. D. E. Knuth, *The Art of Computer Programming, Volume 3: Sorting and Searching*, 2nd ed., Section 6.1 (Sequential Searching and Self-Organizing Lists), Addison-Wesley, 1998.
2. D. D. Sleator and R. E. Tarjan, "Amortized Efficiency of List Update and Paging Rules," *Communications of the ACM*, vol. 28, no. 2, pp. 202–208, 1985.
3. J. L. Bentley and C. C. McGeoch, "Amortized Analyses of Self-Organizing Sequential Search Heuristics," *Communications of the ACM*, vol. 28, no. 4, pp. 404–411, 1985.
4. R. L. Rivest, "On Self-Organizing Sequential Search Heuristics," *Communications of the ACM*, vol. 19, no. 2, pp. 63–67, 1976.
5. S. Albers and J. Westbrook, "Self-Organizing Data Structures," in *Online Algorithms: The State of the Art*, LNCS 1442, Springer, 1998.
6. O. E. Bisong and B. J. Oommen, "Optimizing Self-organizing Lists-on-Lists Using Transitivity and Pursuit-Enhanced Object Partitioning," Springer, 2020. https://doi.org/10.1007/978-3-030-49161-1_20

---

## 10. AI Usage Log & Academic Integrity

All AI assistance across Weeks 1–4 (ChatGPT in Weeks 1–2; Antigravity AI Coding Assistant / Gemini in Weeks 3–4) is transparently documented in [`AI_USAGE_LOG.md`](AI_USAGE_LOG.md). All numerical results in this report match the actual outputs of the submitted C++ programs and CSV/TXT files, and I have prepared [`ORAL_DEFENSE_GUIDE.md`](ORAL_DEFENSE_GUIDE.md) to explain every line of `list.h`, the potential-function proof, and every empirical trade-off live during the defense.
