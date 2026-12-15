# Self-Explanation (draft to study and personalize)

This document is a study aid. Before submitting it, the student should rewrite it in their own words and be able to explain each statement without reading it verbatim.

## Requirement 1 — Three structures and two workloads

I use the same unique keys, initial order, and query sequence for Static, Move-To-Front (MTF), and Transpose. Static does not reorganize the list. MTF moves a found node to the head. Transpose swaps a found node with its predecessor. The program counts one key comparison each time a node is examined. Average comparisons equals total comparisons divided by the number of requests. The skewed workload assigns 80% of requests to a hot set of 20% of keys; the uniform workload samples all keys with equal probability.

## Requirement 2 — Potential-function analysis

For MTF, compare its list with an optimal list-update algorithm's list. Define potential Φ as the number of pairwise inversions between the two lists. Φ is nonnegative and is zero when their relative orders agree. If an item at MTF rank k is requested, moving it to the front creates inversions with some items that precede it in both lists and removes inversions with items that precede it only in MTF. If v items precede the requested item in MTF but follow it in OPT, then ΔΦ from MTF's move is at most k − 1 − 2v. The amortized access cost is therefore at most k + (k − 1 − 2v) = 2(k − v) − 1. The k − v items that precede it in both lists cannot exceed the number of items before it in OPT, so k − v ≤ j where j is the requested item's rank in OPT. OPT's paid adjacent swaps can increase inversion potential by at most one per swap. Including t paid swaps gives an amortized bound no larger than 2(j + t). Summing over requests telescopes the potential changes; because the initial potential is zero and final potential is nonnegative, MTF is 2-competitive in the standard list-update model.

Important cost-model distinction: the code's main measurement is key comparisons. The standard competitive proof also accounts for OPT's paid swaps; do not claim that a comparison-only plot by itself proves the competitive theorem.

For Transpose, use the same inversion potential relative to OPT. A single adjacent swap changes inversion count by at most one, so its potential change is small compared with a possible search cost of Θ(n). There is no analogous universal constant competitive guarantee for Transpose on arbitrary request sequences. For example, if two requested keys stay in the final two positions and are accessed alternately, Transpose swaps them back and forth; each search costs about n comparisons. An offline strategy can pay O(n) once to place both near the front, then serve the alternating requests cheaply. The potential between the two relative orders changes by at most one and does not cancel the Θ(n) access cost. This is a limitation result, not a proof that Transpose is always poor. Under stationary independent access probabilities, Rivest's analysis uses a Markov-chain/stationary-distribution approach to study Transpose's expected cost.

## Requirement 3 — Research

Rivest (1974) analyzes sequential self-organizing search heuristics under fixed independent access probabilities and derives an expected-cost formula for MTF. The 2020 paper by Bisong and Oommen studies adaptive list structures in non-stationary environments and discusses limitations of MTF and Transpose when access patterns change. These sources provide context for why workload assumptions matter. I should be able to explain which claims come from each paper and which conclusions come from my own measurements.

## Requirement 4 — Access trace

The submitted trace is synthetic and documented. It models four phases of 50,000 requests each. In every phase, 80% of requests target a hot group of 20% of the keys, and the hot group changes between phases. Averages are saved every 1,000 searches. This tests whether each strategy responds to a changing access pattern. It is not a real user log; if a real public trace is required, I must add its source and preprocessing details.

## Requirement 5 — Scale

The preliminary experiment measures n = 1,000, 10,000, and 100,000 with 20,000 queries at each size. MTF has the lowest measured average in this sample. The 100,000-item run is not fully converged because the hot set contains 20,000 items and the query budget is also only 20,000. I should not claim this is a steady-state result; the next run should use a query budget that is large enough relative to the hot set, while acknowledging the linear scan cost.

## Defense questions to practice

1. Why does MTF help when access probabilities are skewed?
2. Why is the uniform expected position (n + 1) / 2 for a fixed order?
3. What is an inversion, and why is potential always nonnegative?
4. What does telescoping potential changes mean?
5. Why doesn't the MTF potential proof automatically establish the same guarantee for Transpose?
6. Why are the 100,000-item results preliminary rather than steady-state?
7. How does the program ensure that all three strategies receive the same requests?
