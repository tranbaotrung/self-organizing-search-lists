# Week 2 Report — Self-Organizing Search Lists

**Student:** [Your name]  
**Course / section:** [Course and section]  
**Repository:** [Paste the real repository URL after publishing the project; do not leave this placeholder in the submitted report.]  
**Continuation:** This project continues the Week 1 C++ implementation of Static, Move-To-Front, and Transpose.

## 1. Week 1 feedback addressed

The supervisor confirmed that the Week 1 averages and percentage improvements were arithmetically consistent, but requested verifiable evidence. This submission adds the complete source files, build instructions, captured test output, a hand-traceable example, edge-case tests, CSV data, plots, a documented synthetic access trace, scale measurements, a research-based theoretical discussion, Self-Explanation, and an AI Usage Log.

The Week 1 result table is reproduced by running `experiment.cpp` with the fixed seed in the code:

| Workload | Static | Move-To-Front | Transpose |
|---|---:|---:|---:|
| Stationary skewed 80/20, n=1,000, 200,000 queries | 502.24 | 236.51 | 334.58 |
| Uniform, n=1,000, 200,000 queries | 501.29 | 501.53 | 501.27 |

The measured reductions in the skewed run are approximately 52.9% for MTF and 33.4% for Transpose relative to Static. For uniform access, the expected position in a fixed random order is (n+1)/2 = 500.5, so the measurements are close to the theoretical baseline.

## 2. Implementation and measurement conventions

`list.h` contains a doubly linked list and the three strategies. `findNode()` increments the comparison counter once for each node whose key is checked. The main reported metric is **key comparisons only**; pointer changes and reordering operations are not included in this measurement. `appendUnique()` is used only to build a list when the caller already guarantees unique keys, avoiding the quadratic duplicate scan during large-scale initialization. Normal `insert()` still checks for duplicate keys.

The same initial order and same query sequence are supplied to all three strategies within each scenario. Random seeds are fixed for reproducibility.

## 3. Test suite and verifiable output

Command:

```bash
g++ -std=c++11 -O2 tests.cpp -o tests
./tests
```

Captured output is in `test_results.txt`. The actual final line is:

```text
Result: 35 passed, 0 failed
```

The test suite covers a hand-traceable example, empty and one-element lists, duplicate insertions, removal of head/tail/middle nodes, missing keys, link consistency, cyclic access, a large skewed workload, uniform workload behavior, comparison statistics, and deterministic workload generation. The output log contains each individual `[PASS]` line. The student should also run this command locally and take a screenshot of the terminal output for submission if the instructor explicitly requests a screenshot.

## 4. Hand-traceable example

Initial list: `[1, 2, 3, 4, 5]`; requests: `4, 4, 5, 2`. Each successful search counts one comparison per examined node.

| Strategy | Comparisons by request | Total | Final list |
|---|---|---:|---|
| Static | 4, 4, 5, 2 | 15 | `[1, 2, 3, 4, 5]` |
| MTF | 4, 1, 5, 4 | 14 | `[2, 5, 4, 1, 3]` |
| Transpose | 4, 3, 5, 3 | 15 | `[1, 2, 4, 5, 3]` |

The step-by-step states are in `HAND_TRACE.md`; the same values are printed and asserted in `tests.cpp` and captured in `test_results.txt`.

## 5. Edge-case evidence

Examples confirmed by the test suite:

- Empty list: searching for key 7 returns `false`, performs 0 comparisons, and leaves size 0.
- One element `[42]`: searching for 42 succeeds with 1 comparison; the list remains `[42]`.
- Duplicate insertions: the first insertion of key 7 succeeds, repeated insertions are rejected, and size remains 1.
- Missing key 99 in `[2, 4, 5]`: search returns false after 3 comparisons.
- Removing head, tail, and middle nodes preserves the doubly linked-list invariants.

## 6. Average search cost over time

The plot `trace_cost_over_time.png` was generated from `trace_cost_over_time.csv`, which is written by `trace_experiment.cpp`. The experiment uses a **documented synthetic trace** (not a real user log): n=1,000; 200,000 requests; four phases of 50,000 requests; within each phase 80% of requests target a hot group of 20% of the keys, while 20% target the remaining keys; the hot group changes between phases. The plot records average comparisons in windows of 1,000 requests. Vertical dashed lines mark phase boundaries.

![Search cost over time plot](trace_cost_over_time.png)

Overall averages for this phase-shifting trace were:

| Strategy | Average comparisons per search |
|---|---:|
| Static | 502.689 |
| MTF | 237.736 |
| Transpose | 487.622 |

This trace is useful for observing adaptation when popularity changes. In this particular implementation and generated trace, MTF adapts more quickly than Transpose. This does not mean MTF is always best: the stationary skewed Week 1 experiment showed Transpose improving substantially over its initial performance during a longer run. A real public trace may produce different results.

## 7. Potential-function analysis

### 7.1 MTF: inversion potential and a competitive bound

To compare MTF with an offline optimal list-update algorithm (OPT), let an *inversion* be a pair of items whose relative order differs between MTF's list and OPT's list. Define the potential \(\Phi\) as the number of inversions. It is always nonnegative and is zero when both lists have the same relative order. Assume both algorithms start from the same order, so \(\Phi_0=0\).

Suppose the requested item is at position \(k\) in MTF's list and position \(j\) in OPT's list. Let \(v\) be the number of items that occur before the requested item in MTF but after it in OPT. Moving the requested item to the front creates at most \(k-1-v\) inversions and removes \(v\), so the potential change caused by MTF's move is

\[
\Delta\Phi \le (k-1-v)-v = k-1-2v.
\]

The amortized access cost is actual cost plus potential change. Since the access itself costs \(k\) comparisons,

\[
\hat c_{MTF}=k+\Delta\Phi \le 2(k-v)-1.
\]

The \(k-v\) items before the requested item in both lists cannot exceed its rank in OPT, so \(k-v\le j\). Thus the amortized cost for this access is at most \(2j-1\). If OPT makes \(t\) paid adjacent swaps, these can increase inversion potential by at most \(t\); including those operations gives a bound no larger than \(2(j+t)\). Summing over all accesses telescopes the potential changes. Since the initial potential is zero and the final potential is nonnegative, the standard list-update analysis gives a 2-competitive bound for MTF against OPT.

**Important distinction:** the experiment counts key comparisons, not every pointer update. The competitive proof uses the standard list-update cost model and includes OPT's paid swaps. The plots provide empirical comparison evidence; they do not by themselves prove the theorem.

### 7.2 Transpose: potential analysis and its limitation

Use the same inversion potential relative to OPT. A Transpose operation swaps only one adjacent pair, so it changes the inversion count by at most one. However, a search may still cost \(k=\Theta(n)\) comparisons. The potential change of at most one cannot always compensate for this cost, so this argument does **not** produce a universal constant competitive bound for Transpose.

A counterexample explains why. Let two keys \(x\) and \(y\) occupy the final two positions and repeatedly access them in alternating order, \(x,y,x,y,\ldots\). Transpose swaps them back and forth between the last two positions; every search costs about \(n\) comparisons. An offline strategy can pay a one-time \(O(n)\) cost to move both keys near the front and then serve each alternating request in constant access cost. The relative order of \(x\) and \(y\) in the inversion potential changes by at most one each time and alternates, so it does not cancel the \(\Theta(n)\) search cost over each pair of requests. This demonstrates a limitation of Transpose under adversarial sequences; it does not imply that Transpose performs poorly for every stationary probability distribution.

For independent fixed access probabilities, Rivest's classic paper analyzes the expected steady-state cost of MTF and studies Transpose through the stationary distribution of a finite Markov chain. The assumptions matter: stationary probabilistic workloads and arbitrary adversarial sequences are different models.

## 8. Research references

1. R. L. Rivest, “On Self-Organizing Sequential Search Heuristics,” *Communications of the ACM*, 1976. PDF: https://people.csail.mit.edu/rivest/pubs/Riv74d.pdf. The paper studies fixed independent access probabilities, gives an expected-cost formula for MTF, and analyzes the Transpose rule using a Markov-chain model.
2. S. Albers and J. Westbrook, “Self-Organizing Data Structures,” survey chapter. PDF: https://www14.in.tum.de/personen/albers/papers/chapter.pdf. This source explains the list-update cost model, free and paid exchanges, and competitive analysis.
3. O. Ekaba Bisong and B. John Oommen, “Optimizing Self-organizing Lists-on-Lists Using Transitivity and Pursuit-Enhanced Object Partitioning,” in *IFIP Advances in Information and Communication Technology*, vol. 583, pp. 227–240, 2020. DOI: https://doi.org/10.1007/978-3-030-49161-1_20. This paper studies adaptive list structures for non-stationary environments and discusses limitations of MTF and Transpose when access patterns change.

## 9. Preliminary scale experiment

`scale_experiment.cpp` tested n = 1,000, 10,000, and 100,000 with 20,000 requests per size, a stationary 80/20 workload, and seed `20261215`.

| n | Queries | Static | MTF | Transpose |
|---:|---:|---:|---:|---:|
| 1,000 | 20,000 | 507.524 | 243.028 | 485.184 |
| 10,000 | 20,000 | 5,043.849 | 2,668.275 | 5,041.589 |
| 100,000 | 20,000 | 50,131.758 | 41,714.049 | 50,131.535 |

![Preliminary scale plot](scale_results.png)

MTF has the lowest measured average in this preliminary sample at all three sizes. However, at n = 100,000 the hot set contains 20,000 keys and the trace has only 20,000 requests, so the run is too short to establish steady-state adaptation across the hot set. This result must be labeled preliminary. A longer run is planned, but a linked-list search is linear and the larger experiment is computationally expensive.

## 10. Deliverables and next steps

Included in this package: source code, build/run instructions, test output, hand trace, edge-case evidence, trace and scale CSVs, plots, research references, Self-Explanation, and AI Usage Log. The remote repository URL must be added after the student publishes the project. A screenshot of a local terminal run should be captured by the student if the course form specifically requires a screenshot.
