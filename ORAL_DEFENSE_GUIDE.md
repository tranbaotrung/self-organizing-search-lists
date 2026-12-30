# Oral & Live Defense Preparation Guide

**Student:** Trần Nguyễn Bảo Trung (`25110070`)  
**Topic:** 910 — Self-Organizing Search Lists  

Use this guide to rehearse the live code walkthrough, whiteboard potential-function proof, and answers to likely reviewer/committee questions before the defense (`04-01` Phản biện & `12-01` Hội đồng).

---

## 1. Live Code Walkthrough (`list.h`)

If asked to explain how reorganization works in $O(1)$ without breaking pointers:

1. **`LinearList::search(int key, int& comparisons)` (lines 68–75):**
   - Calls `findNode(key, comparisons)` which walks `cur = head; cur = cur->next;` and increments `comparisons` on every node visited.
   - Updates `totalComparisons` and `totalSearches`.
   - Only calls `onHit(node)` if `node != 0` (missed searches never modify the list).
2. **`MoveToFrontList::onHit(Node* node)` (lines 151–155):**
   - Guard: `if (node == head) return;` (avoid self-looping `head`).
   - `unlink(node)`: Connects `node->prev->next = node->next` (or updates `head`) and `node->next->prev = node->prev` (or updates `tail`), then zeroes `node->prev` and `node->next`.
   - `pushFront(node)`: Sets `node->next = head`, updates `head->prev = node` (or `tail = node` if empty), sets `head = node`.
3. **`TransposeList::onHit(Node* node)` (lines 162–175):**
   - Let `p = node->prev`. Guard: `if (p == 0) return;` (already at head).
   - Capture neighbors: `pp = p->prev` and `nn = node->next`.
   - Rewire `pp <-> node <-> p <-> nn`:
     - Left boundary: `if (pp != 0) pp->next = node; else head = node;`
     - Middle link: `node->prev = pp; node->next = p; p->prev = node; p->next = nn;`
     - Right boundary: `if (nn != 0) nn->prev = p; else tail = p;`
4. **`appendUnique(int key)` (lines 91–98, added by `25110070` in Week 2):**
   - Regular `insert(key)` calls `findNode` first to reject duplicates, which makes initializing `n = 100,000` keys take $O(n^2)$ (~5 billion comparisons).
   - `appendUnique(key)` appends directly to `tail` in $O(1)$ when the benchmark already guarantees unique shuffled keys, making initialization $O(n)$.

---

## 2. Whiteboard Cheat Sheet: Potential-Function Proof (2 minutes)

Memorize these 5 lines to write cleanly on the board:
1. **Potential:** $\Phi =$ number of inversions between MTF and OPT ($\Phi \ge 0$, $\Phi_0 = 0$).
2. **Setup:** Requested item $x$ is at rank $k$ in MTF, rank $j$ in OPT. Among the $k - 1$ items before $x$ in MTF:
   - $v$ items are *after* $x$ in OPT (inverted).
   - $k - 1 - v$ items are *before* $x$ in OPT $\implies k - 1 - v \le j - 1 \implies k - v \le j$.
3. **MTF move:** Moving $x$ to front destroys all $v$ inversions and creates at most $k - 1 - v$ new ones:
   $$\Delta\Phi_{\text{MTF}} \le (k - 1 - v) - v = k - 1 - 2v$$
4. **Amortized cost:**
   $$\hat{c} = k + \Delta\Phi_{\text{MTF}} \le 2(k - v) - 1 \le 2j - 1$$
5. **Telescoping:** Add OPT's paid swaps ($\le 1$ inversion each) and sum over all requests: $\sum c_{\text{MTF}} + \Phi_m - \Phi_0 \le 2 \cdot \text{Cost}(\text{OPT})$. Since $\Phi_0 = 0$ and $\Phi_m \ge 0$, $\text{Cost}(\text{MTF}) \le 2 \cdot \text{Cost}(\text{OPT})$.

---

## 3. High-Probability Reviewer & Committee Q&A

**Q1: Why does MTF beat Transpose on your Apache log (`210.16` vs. `493.35`) when Rivest (1976) proved Transpose is better than MTF?**
> Rivest's theorem assumes **stationary, independent** draws over an **infinite** horizon (steady state). Our 2,000,000-query stationary experiment actually confirms Rivest (`Transpose last-half = 200.29 < MTF = 235.44`). The Apache log has only `9,091` queries across `1,212` items (53% singletons) with bursty page-load locality. Transpose only moves a hit item 1 slot per access, so it cannot reach steady state before the trace ends, whereas MTF promotes hot resources to rank 1 immediately.

**Q2: Your MTF/OPT_static ratio on the Apache log is `1.6627 <= 2.0`. Does that *prove* the Sleator-Tarjan theorem?**
> No—an experiment on one trace cannot *prove* a universal theorem; it **empirically verifies** that our implementation satisfies the bound on real data. Also, `OPT_static` is the optimal *static* list (zero swaps), whereas the full Sleator-Tarjan theorem compares MTF against any *dynamic* offline algorithm OPT that may also pay for swaps.

**Q3: On the adversarial cyclic workload (`1, 2, ..., n` repeated), MTF scored `1000.00` while Static scored `500.50`. Isn't that a violation of 2-competitiveness?**
> No! `1000 / 500.50 = 1.998 <= 2.0`—it is actually the **exact tight worst case** showing that the factor of 2 in MTF's competitive bound cannot be improved!

**Q4: At `n = 100,000`, MTF's reduction over Static dropped from `-52.1%` (at `n = 1,000`) to `-16.8%`. Does MTF stop working at large scale?**
> No—that drop is a **warmup-budget effect**, not a failure of MTF. At `n = 100,000`, there are `20,000` hot keys sharing only `16,000` hot queries (`0.8` hits per hot key on average), so nearly half the hot keys are never even touched once during the 20,000-query run. If we scaled `q` proportionally to `n` (e.g., `q = 20,000,000`), MTF would again achieve ~`-52%`. Meanwhile, Transpose achieved `0.00%` reduction at `n = 100,000` because moving an item from rank 50,000 to rank 1 takes 50,000 hits.

**Q5: How do we know which code is yours (`25110070`) vs. Round 1 (`25110029`)?**
> I hashed every file with SHA-256 against the public Round 1 repo (`khanggia1122-bot/Self-Organizing-Search-Lists-`) and documented the exact table in `README.md` and `DEVELOPMENT_LOG.md`. The 4 core Round 1 files (`experiment.cpp`, `tests.cpp`, `theory.h`, `workload.h`) are unmodified; I added `appendUnique` to `list.h`, plus `trace_experiment.cpp`, `scale_experiment.cpp`, `real_trace_experiment.cpp`, the Apache preprocessing pipeline, CI, plots, and all final-round analysis and reports.

**Q6: Why did you exclude `apache_logs_raw.txt` from Git?**
> Raw Apache Combined Logs contain client IP addresses, referrers, and User-Agent strings. Excluding the raw file via `.gitignore` and committing only `scripts/preprocess_apache_trace.py` plus the anonymized integer query trace (`data/apache_trace_queries.txt`) ensures privacy while keeping the experiment 100% reproducible.
