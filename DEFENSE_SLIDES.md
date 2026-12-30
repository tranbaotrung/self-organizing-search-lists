# Oral Defense Presentation Slides: Self-Organizing Search Lists

- **Topic:** 910 — Self-Organizing Search Lists (Final Round)
- **Presenter:** Trần Nguyễn Bảo Trung (`25110070`)
- **Course:** Data Structures and Algorithms (`DASA240179E_01FIE`) — HCMUTE
- **Supervisor:** Huỳnh Xuân Phụng
- **Suggested Duration:** 10–12 minutes + Q&A

---

## Slide 1 — Title & Continuation Context
- **Title:** Self-Organizing Search Lists: Amortized Analysis & Empirical Evaluation
- **Student:** Trần Nguyễn Bảo Trung (`25110070`) | **Supervisor:** Huỳnh Xuân Phụng
- **Reference:** Knuth, *TAOCP Vol. 3, Sec. 6.1* & Sleator–Tarjan (1985)
- **Round 1 → Final Round Continuity:**
  - Inherited 4 core files (`experiment.cpp`, `tests.cpp`, `theory.h`, `workload.h`) byte-identically from MSSV `25110029` (with permission).
  - Extended with `appendUnique` in `list.h`, synthetic & real public traces, scale benchmarks (`1k/10k/100k`), `OPT_static` verification, and CI.

---

## Slide 2 — Problem & Three Strategies
- **Goal:** Reduce linear-search comparisons on skewed/bursty workloads without trees or hash tables.
- **Three Strategies (Doubly Linked List, $O(1)$ reorganization on hit):**
  1. **Static:** Never reorders (`onHit` is a no-op).
  2. **Move-To-Front (MTF):** Moves hit node to `head` (`unlink` + `pushFront`).
  3. **Transpose:** Swaps hit node with immediate predecessor `node->prev`.

---

## Slide 3 — Implementation Walkthrough (`list.h`)
- Abstract base class `LinearList` with virtual `onHit(Node*)`.
- **Fairness:** Deterministic `xorshift64*` PRNG (`workload.h`) guarantees identical initial order & query sequence.
- **Pointer safety:** `isLinkConsistent()` verifies `prev`/`next`, `head`/`tail`, and `count` across all 35 unit tests.
- **Performance fix (Week 2):** `appendUnique(int key)` avoids $O(n^2)$ duplicate-checked initialization at `n = 100,000`.

---

## Slide 4 — Hand-Trace & Test Verification
- **Hand-Traceable Example:** Initial `[1, 2, 3, 4, 5]`, queries `4, 4, 5, 2`:
  - Static: `4 + 4 + 5 + 2 = 15`
  - **MTF:** `4 + 1 + 5 + 4 = 14` (second `4` hits at rank 1)
  - Transpose: `4 + 3 + 5 + 3 = 15`
- **Verification:** `35/35` tests passing locally & on GitHub Actions CI (`ubuntu-latest`, `-std=c++11 -O2 -Wall -Wextra`, 0 warnings).
- **Edge cases:** Empty list, single element, missing key, duplicate insert, head/tail/middle deletion, adversarial cyclic access.

---

## Slide 5 — Stationary Benchmarks (`n = 1,000`)
- **Skewed 80/20 (`200k` queries):**
  - Static: `502.24` | **MTF: `236.51` (`-52.91%`, theory `235.79`)** | Transpose: `334.58` (`-33.38%`)
- **Uniform (`200k` queries):**
  - Static `501.29` ≈ MTF `501.53` ≈ Transpose `501.27` (theory `(n+1)/2 = 500.50`).
- **Adversarial Cyclic (`1..n` repeated):**
  - Static `500.50` | Transpose `500.60` | **MTF `997.50` (last half `1000.00` = `2x Static`)**.
- **Long-Run Skewed 80/20 (`2,000,000` queries — Rivest 1976 Crossover):**
  - MTF `235.55` (last half `235.44`) vs. **Transpose `213.85` (last half `200.29`)**!

---

## Slide 6 — Amortized Analysis: MTF Potential Function
- **Potential $\Phi$:** Number of pairwise inversions between MTF's list and OPT's list ($\Phi \ge 0$, $\Phi_0 = 0$).
- On accessing item at rank $k$ in MTF, rank $j$ in OPT ($v$ inverted predecessors, $k-1-v \le j-1$ shared predecessors):
  - $\Delta\Phi_{\text{MTF}} \le (k - 1 - v) - v = k - 1 - 2v$
  - $\hat{c} = k + \Delta\Phi_{\text{MTF}} \le 2(k - v) - 1 \le 2j - 1$
- Including OPT's paid swaps and telescoping $\sum \Delta\Phi = \Phi_m - \Phi_0 \ge 0$:
  $$\text{Cost}(\text{MTF}) \le 2 \cdot \text{Cost}(\text{OPT})$$

---

## Slide 7 — Why Transpose Lacks a Constant Competitive Bound
- Under the same inversion potential $\Phi$, one adjacent swap changes $\Phi$ by at most $\pm 1$, which cannot offset a $\Theta(n)$ search.
- **Counterexample:** Alternating requests to the last two elements $(a, b)$ at ranks $n-1$ and $n$:
  - Transpose swaps $a \leftrightarrow b$ forever, paying $\approx n$ comparisons per query.
  - OPT pays $O(n)$ once to move both to the front, then $O(1)$ per query.
- **Takeaway:** Transpose can win in *stationary steady state* (Rivest 1976), but has **no worst-case competitive guarantee** on arbitrary/non-stationary traces.

---

## Slide 8 — Real Public Access Trace (Apache HTTP Log)
- **Source:** Elastic Examples Apache HTTP Access Log (Apache 2.0 License).
- **Privacy-Safe Preprocessing (`scripts/preprocess_apache_trace.py`):**
  - Stripped client IPs, referrers, User-Agents (raw file excluded via `.gitignore`).
  - Filtered `GET 200` (`9,091 / 10,000`), normalized URLs → `n = 1,212` unique keys (`52.97%` singletons, top 20% = `83.38%` of traffic).
- **Results (`real_trace_cost_over_time.svg`):**
  - Static: `620.576` (`617.6 → 616.6`)
  - **MTF: `210.162` (`-66.13%`, `240.5 → 211.0`)**
  - Transpose: `493.354` (`-20.50%`, `603.8 → 389.8`)
  - `OPT_static`: `126.399`

---

## Slide 9 — Research Claim Verification & Real vs. Synthetic Trade-Offs
- **Verified Sleator–Tarjan / Bentley–McGeoch Bound on Real Traffic:**
  - `MTF / OPT_static = 210.162 / 126.399 = 1.6627 <= 2.0000` (PASS)
  - `Transpose / OPT_static = 493.354 / 126.399 = 3.9031` (exceeds 2.0)
- **4-Phase Shifting Synthetic Trace (`trace_cost_over_time.png`, `200k` queries):**
  - Static `502.689` | **MTF `237.736`** | Transpose `487.622`.
- **Key Contrast:** Real web logs have bursty temporal locality (page loads fetch HTML+CSS+images together), amplifying MTF's advantage (`-66.13%` vs. `-52.91%` on stationary 80/20).

---

## Slide 10 — Scalability & Warmup Analysis (`1k / 10k / 100k`)
- **Fixed budget (`q = 20,000`, skewed 80/20, `scale_results.png`):**
  - `n = 1,000`: Static `507.5` | **MTF `243.0` (`-52.1%`)** | Transpose `485.2`
  - `n = 10,000`: Static `5,043.8` | **MTF `2,668.3` (`-47.1%`)** | Transpose `5,041.6`
  - `n = 100,000`: Static `50,131.8` | **MTF `41,714.0` (`-16.8%`)** | Transpose `50,131.5`
- **Why MTF persists at every scale:**
  - Transpose needs $\approx n/2$ hits per hot key to climb to the front → stalls completely at $n \ge 10,000$.
  - At `n = 100,000`, `20,000` hot keys average only `0.8` hits each (transient warmup, not steady state), yet MTF's 1-hit promotion still saves `16.8%`.

---

## Slide 11 — Engineering Quality & Transparency
- **SHA-256 attribution:** Clear separation of Round 1 (`25110029`) vs. Weeks 2–4 (`25110070`).
- **Automated CI:** GitHub Actions builds all 5 targets and runs `tests` + `real_trace_experiment` on every push.
- **Full Audit Trail:** `DEVELOPMENT_LOG.md`, `AI_USAGE_LOG.md`, and complete commit history (including minor formatting fixes like `2c371a8`).

---

## Slide 12 — Conclusion & Takeaways
1. **MTF** is the practical winner for real-world, bursty, non-stationary, and large-scale workloads—backed by a **2-competitive** amortized guarantee (`1.6627 <= 2.0` empirically).
2. **Transpose** only beats MTF in **long-horizon stationary** workloads (`200.29` vs. `235.44` at 2M queries, confirming Rivest 1976).
3. **Static** is only competitive on uniform or adversarial cyclic sequences.
- *Thank you — ready for live code walkthrough and Q&A!*
