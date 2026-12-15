# Access trace and scale experiment

## Executed synthetic access trace

`trace_experiment.cpp` creates a documented synthetic trace to model a service where a small subset of files/pages is popular and popularity changes over time.

- List size: n = 1,000 unique keys.
- Total requests: 200,000.
- Four phases, 50,000 requests per phase.
- In each phase, 80% of requests target a hot group containing 20% of the list; 20% target the complement.
- The hot group shifts between phases to represent non-stationary access/locality.
- RNG seed: `20261215`.
- Averages are recorded for every 1,000 requests in `trace_cost_over_time.csv`.
- Plot: `trace_cost_over_time.png`.

This is a synthetic trace, not a downloaded real-world click/file log. It is allowed as a documented synthetic trace in the assignment statement. If the instructor specifically requires a public real trace, replace or supplement it with a public, privacy-safe trace and document its source and preprocessing.

## Preliminary scale experiment

`scale_experiment.cpp` runs a stationary 80/20 workload for n = 1,000, 10,000, and 100,000. The submitted run uses 20,000 requests for each size, seed `20261215`, and reports average comparisons per search in `scale_results.csv`.

| n | Requests | Static | MTF | Transpose |
|---:|---:|---:|---:|---:|
| 1,000 | 20,000 | 507.524 | 243.028 | 485.184 |
| 10,000 | 20,000 | 5,043.849 | 2,668.275 | 5,041.589 |
| 100,000 | 20,000 | 50,131.758 | 41,714.049 | 50,131.535 |

Interpretation and limitation:

- MTF has the lowest average in this preliminary sample at all three sizes.
- At n = 100,000, the hot set has 20,000 keys but only 20,000 requests are generated. Therefore, there are not enough requests to establish steady-state adaptation across the hot set. The smaller observed advantage must not be interpreted as a universal scaling law.
- A stronger follow-up scale run should use a query budget proportional to n or report a convergence curve, but the linked-list scan cost makes the n = 100,000 run expensive. Keep query counts and stopping rules explicit when comparing sizes.

## Plan for a public real trace (if required)

1. Choose a public web-click or file-access trace with clear redistribution/use terms.
2. Use only event IDs/keys and timestamps needed for access order; exclude personal identifiers and sensitive fields.
3. Map each distinct resource to an integer key and preserve chronological order.
4. Document source URL, retrieval date, filtering, missing-data handling, list size, and query count.
5. Run each strategy against the exact same initial order and exact same trace.
6. Publish the processed trace or a reproducible preprocessing script, subject to the dataset's license.
