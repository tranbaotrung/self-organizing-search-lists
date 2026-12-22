#include <algorithm>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <utility>
#include <vector>
#include "list.h"
#include "workload.h"

using namespace std;

int main(int argc, char** argv) {
    string tracePath = "data/apache_trace_queries.txt";
    int window = 250;
    if (argc > 1) tracePath = argv[1];
    if (argc > 2) window = atoi(argv[2]);
    if (window <= 0) {
        cerr << "Window size must be positive.\n";
        return 1;
    }

    ifstream in(tracePath.c_str());
    if (!in) {
        cerr << "Error: cannot open trace file: " << tracePath << "\n";
        return 1;
    }

    int n = 0;
    int q = 0;
    if (!(in >> n >> q) || n <= 0 || q <= 0) {
        cerr << "Error: invalid trace header.\n";
        return 1;
    }

    vector<int> queries(q);
    vector<int> freq(n, 0);
    for (int i = 0; i < q; ++i) {
        if (!(in >> queries[i]) || queries[i] < 0 || queries[i] >= n) {
            cerr << "Error: invalid key at query index " << i << "\n";
            return 1;
        }
        freq[queries[i]]++;
    }
    in.close();

    // Deterministic shuffled initial order using the project's shared Rng.
    Rng rng(20261222ULL);
    vector<int> initialOrder(n);
    makeShuffledKeys(&initialOrder[0], n, rng);

    // Offline static optimal order: descending by total trace frequency.
    vector<pair<int, int> > freqPairs(n);
    for (int i = 0; i < n; ++i) {
        freqPairs[i] = make_pair(freq[i], i);
    }
    sort(freqPairs.begin(), freqPairs.end(),
         [](const pair<int, int>& a, const pair<int, int>& b) {
             if (a.first != b.first) return a.first > b.first;
             return a.second < b.second;
         });
    vector<int> optOrder(n);
    for (int i = 0; i < n; ++i) optOrder[i] = freqPairs[i].second;

    StaticList sList;
    MoveToFrontList mList;
    TransposeList tList;
    StaticList optList;

    for (int i = 0; i < n; ++i) {
        sList.appendUnique(initialOrder[i]);
        mList.appendUnique(initialOrder[i]);
        tList.appendUnique(initialOrder[i]);
        optList.appendUnique(optOrder[i]);
    }

    ofstream csv("real_trace_cost_over_time.csv");
    csv << "searches,static_avg,mtf_avg,transpose_avg,opt_static_avg\n";

    long long winSum[4] = {0, 0, 0, 0};
    long long first1000[4] = {0, 0, 0, 0};
    long long last1000[4] = {0, 0, 0, 0};
    int edgeSpan = min(1000, q);

    for (int i = 0; i < q; ++i) {
        int cs = 0, cm = 0, ct = 0, co = 0;
        sList.search(queries[i], cs);
        mList.search(queries[i], cm);
        tList.search(queries[i], ct);
        optList.search(queries[i], co);

        winSum[0] += cs;
        winSum[1] += cm;
        winSum[2] += ct;
        winSum[3] += co;

        if (i < edgeSpan) {
            first1000[0] += cs;
            first1000[1] += cm;
            first1000[2] += ct;
            first1000[3] += co;
        }
        if (i >= q - edgeSpan) {
            last1000[0] += cs;
            last1000[1] += cm;
            last1000[2] += ct;
            last1000[3] += co;
        }

        if ((i + 1) % window == 0) {
            csv << (i + 1) << ',' << fixed << setprecision(3)
                << (double)winSum[0] / window << ','
                << (double)winSum[1] / window << ','
                << (double)winSum[2] / window << ','
                << (double)winSum[3] / window << '\n';
            for (int k = 0; k < 4; ++k) winSum[k] = 0;
        }
    }
    csv.close();

    double avgS = sList.averageComparisons();
    double avgM = mList.averageComparisons();
    double avgT = tList.averageComparisons();
    double avgO = optList.averageComparisons();

    double mtfRed = 100.0 * (avgS - avgM) / avgS;
    double trRed = 100.0 * (avgS - avgT) / avgS;
    double mtfVsOpt = avgM / avgO;
    double trVsOpt = avgT / avgO;

    cout << "Public Apache HTTP Access Trace Experiment\n";
    cout << "Trace file: " << tracePath << "\n";
    cout << "Unique resources (n): " << n << ", Total queries (q): " << q
         << ", Window: " << window << ", Initial-order seed: 20261222\n\n";
    cout << fixed << setprecision(3);
    cout << "Overall average comparisons per search:\n";
    cout << "  Static (random init):  " << avgS << "\n";
    cout << "  Move-To-Front (MTF):   " << avgM << "  (" << setprecision(2) << mtfRed << "% reduction vs Static)\n";
    cout << setprecision(3);
    cout << "  Transpose:             " << avgT << "  (" << setprecision(2) << trRed << "% reduction vs Static)\n";
    cout << setprecision(3);
    cout << "  OPT_static (offline):  " << avgO << "\n\n";

    cout << "Quantitative Claim Verification (Sleator-Tarjan 1985 / Bentley-McGeoch 1985):\n";
    cout << "  MTF / OPT_static ratio:       " << setprecision(4) << mtfVsOpt
         << (mtfVsOpt <= 2.0 ? "  [PASS: <= 2.0000]" : "  [EXCEEDS 2.0]") << "\n";
    cout << "  Transpose / OPT_static ratio: " << setprecision(4) << trVsOpt << "\n\n";

    cout << setprecision(3);
    cout << "Learning Curve (First " << edgeSpan << " vs Last " << edgeSpan << " queries):\n";
    cout << "  Static:     " << (double)first1000[0] / edgeSpan << " -> " << (double)last1000[0] / edgeSpan << "\n";
    cout << "  MTF:        " << (double)first1000[1] / edgeSpan << " -> " << (double)last1000[1] / edgeSpan << "\n";
    cout << "  Transpose:  " << (double)first1000[2] / edgeSpan << " -> " << (double)last1000[2] / edgeSpan << "\n";
    cout << "  OPT_static: " << (double)first1000[3] / edgeSpan << " -> " << (double)last1000[3] / edgeSpan << "\n\n";

    cout << "Link consistency check: "
         << (sList.isLinkConsistent() && mList.isLinkConsistent() &&
             tList.isLinkConsistent() && optList.isLinkConsistent()
             ? "PASS" : "FAIL")
         << "\n";
    cout << "Saved real_trace_cost_over_time.csv\n";
    return 0;
}
