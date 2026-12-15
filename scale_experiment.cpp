#include <iostream>
#include <fstream>
#include <iomanip>
#include <vector>
#include <algorithm>
#include <cstdlib>
#include "list.h"
#include "workload.h"

using namespace std;

struct Result { double avg; long long total; };

Result run(LinearList& list, const vector<int>& order, const vector<int>& queries) {
    for (size_t i = 0; i < order.size(); ++i) list.appendUnique(order[i]);
    long long total = 0;
    for (size_t i = 0; i < queries.size(); ++i) {
        int comparisons = 0;
        list.search(queries[i], comparisons);
        total += comparisons;
    }
    Result r;
    r.total = total;
    r.avg = queries.empty() ? 0.0 : (double)total / queries.size();
    return r;
}

void runScale(int n, int q, Rng& rng, ofstream& csv) {
    int hotCount = max(1, n / 5);
    vector<int> order(n), queries(q);
    for (int i = 0; i < n; ++i) order[i] = i;
    for (int i = n - 1; i > 0; --i) {
        int j = rng.nextInt(i + 1);
        swap(order[i], order[j]);
    }
    // Stationary skewed 80/20 workload: hot set is IDs [0, hotCount).
    for (int i = 0; i < q; ++i) {
        if (rng.nextInt(100) < 80) queries[i] = rng.nextInt(hotCount);
        else queries[i] = hotCount + rng.nextInt(n - hotCount);
    }
    StaticList s; MoveToFrontList m; TransposeList t;
    Result rs = run(s, order, queries);
    Result rm = run(m, order, queries);
    Result rt = run(t, order, queries);
    cout << n << ',' << q << ',' << fixed << setprecision(3)
         << rs.avg << ',' << rm.avg << ',' << rt.avg << endl;
    csv << n << ',' << q << ',' << setprecision(8) << rs.avg << ',' << rm.avg << ',' << rt.avg << '\n';
}

int main(int argc, char** argv) {
    int q = 20000;
    if (argc > 1) q = atoi(argv[1]);
    if (q <= 0) { cerr << "Query count must be positive.\n"; return 1; }
    Rng rng(20261215ULL);
    ofstream csv("scale_results.csv");
    csv << "n,queries,static_avg,mtf_avg,transpose_avg\n";
    cout << "Stationary skewed 80/20 workload; seed=20261215\n";
    cout << "n,queries,static_avg,mtf_avg,transpose_avg\n";
    runScale(1000, q, rng, csv);
    runScale(10000, q, rng, csv);
    runScale(100000, q, rng, csv);
    csv.close();
    cout << "Saved scale_results.csv\n";
}
