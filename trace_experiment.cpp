#include <iostream>
#include <fstream>
#include <vector>
#include <algorithm>
#include <iomanip>
#include "list.h"
#include "workload.h"
using namespace std;

int main() {
    const int n = 1000, q = 200000, hot = n / 5, block = 1000;
    Rng rng(20261215ULL);
    vector<int> order(n), queries(q);
    for (int i = 0; i < n; ++i) order[i] = i;
    for (int i = n - 1; i > 0; --i) swap(order[i], order[rng.nextInt(i + 1)]);

    // Documented synthetic trace: 4 phases, each 50,000 requests.
    // In each phase, 80% requests target that phase's hot group (20% of n);
    // 20% target the remaining keys. The hot group shifts every phase to model
    // changing popularity/locality in a website or file-access workload.
    const int phaseLength = q / 4;
    for (int i = 0; i < q; ++i) {
        int phase = i / phaseLength;
        int hotStart = (phase * hot) % n;
        if (rng.nextInt(100) < 80) {
            queries[i] = hotStart + rng.nextInt(hot);
        } else {
            int k = rng.nextInt(n - hot);
            int candidate = k;
            // Map uniformly to the complement of the phase hot interval.
            if (candidate >= hotStart) candidate += hot;
            if (candidate >= n) candidate -= n;
            queries[i] = candidate;
        }
    }

    ofstream csv("trace_cost_over_time.csv");
    csv << "searches,phase,static_avg,mtf_avg,transpose_avg\n";
    StaticList s; MoveToFrontList m; TransposeList t;
    LinearList* lists[3] = {&s, &m, &t};
    for (int k = 0; k < 3; ++k) for (int x : order) lists[k]->appendUnique(x);
    long long sums[3] = {0,0,0};
    cout << "Synthetic phase-shifting access trace: n=" << n << ", queries=" << q
         << ", phase length=" << phaseLength << ", window=" << block << "\n";
    for (int i = 0; i < q; ++i) {
        int c;
        lists[0]->search(queries[i], c); sums[0] += c;
        lists[1]->search(queries[i], c); sums[1] += c;
        lists[2]->search(queries[i], c); sums[2] += c;
        if ((i + 1) % block == 0) {
            int phase = i / phaseLength;
            csv << (i + 1) << ',' << phase + 1 << ','
                << (double)sums[0] / block << ',' << (double)sums[1] / block << ','
                << (double)sums[2] / block << '\n';
            sums[0] = sums[1] = sums[2] = 0;
        }
    }
    csv.close();
    cout << "Saved trace_cost_over_time.csv\n";
    cout << fixed << setprecision(3)
         << "Overall average comparisons: Static=" << lists[0]->averageComparisons()
         << ", MTF=" << lists[1]->averageComparisons()
         << ", Transpose=" << lists[2]->averageComparisons() << "\n";
}
