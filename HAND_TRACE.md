# Hand-traceable example and edge case

## Example

Initial list: `[1, 2, 3, 4, 5]`  
Successful search sequence: `4, 4, 5, 2`  
Counting convention: one comparison each time the search key is compared with a node's key. All requests are present in the list.

### Static

| Request | Comparisons | List after search |
|---|---:|---|
| 4 | 4 | `[1, 2, 3, 4, 5]` |
| 4 | 4 | `[1, 2, 3, 4, 5]` |
| 5 | 5 | `[1, 2, 3, 4, 5]` |
| 2 | 2 | `[1, 2, 3, 4, 5]` |
| **Total** | **15** | unchanged |

### Move-To-Front

| Request | Comparisons | List after search |
|---|---:|---|
| 4 | 4 | `[4, 1, 2, 3, 5]` |
| 4 | 1 | `[4, 1, 2, 3, 5]` |
| 5 | 5 | `[5, 4, 1, 2, 3]` |
| 2 | 4 | `[2, 5, 4, 1, 3]` |
| **Total** | **14** | `[2, 5, 4, 1, 3]` |

### Transpose

| Request | Comparisons | List after search |
|---|---:|---|
| 4 | 4 | `[1, 2, 4, 3, 5]` |
| 4 | 3 | `[1, 4, 2, 3, 5]` |
| 5 | 5 | `[1, 4, 2, 5, 3]` |
| 2 | 3 | `[1, 2, 4, 5, 3]` |
| **Total** | **15** | `[1, 2, 4, 5, 3]` |

These values match the output printed by `tests.cpp` in `test_results.txt`. They also match the three hand-trace assertions in the test suite.

## Edge cases from the test suite

- Empty list, search for 7: `found = false`, comparisons = 0, size remains 0.
- Empty list, remove 7: returns false.
- Single-element list `[42]`, search for 42: found, 1 comparison, list remains `[42]`.
- Insert duplicate key 7 repeatedly: only the first insert succeeds; size remains 1.
- Missing key 99 in a three-element list `[2, 4, 5]`: not found after 3 comparisons; list unchanged.
- Delete head, tail, and middle node: links remain consistent according to `isLinkConsistent()`.

The actual PASS/FAIL lines are in `test_results.txt`.
