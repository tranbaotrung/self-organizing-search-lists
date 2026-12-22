#!/usr/bin/env python3
"""
Preprocess the public Elastic Examples Apache HTTP access log into an anonymized
integer-key query trace for Self-Organizing Search Lists experiments.

Source:
  Elastic Examples — Apache HTTP Access Logs (Apache License 2.0)
  https://github.com/elastic/examples/blob/master/Common%20Data%20Formats/apache_logs/apache_logs

Preprocessing steps:
  1. Parse Apache Combined Log lines; keep only HTTP method, request path, and
     HTTP status code. Discard client IP addresses, referrers, and User-Agent
     strings (privacy-safe anonymization).
  2. Filter to successful GET requests (method == "GET" and status == 200).
  3. Normalize each request path by stripping any query string ("?...") and
     collapsing redundant slashes.
  4. Preserve exact chronological order from the log. Map each unique normalized
     path to a 0-based integer key in order of first appearance.
  5. Save:
       - data/apache_trace_queries.txt : "<n> <q>\\n" followed by q integer keys
       - data/apache_trace_metadata.txt: reproducible summary statistics
"""

import collections
import os
import re
import sys

LOG_RE = re.compile(
    r'"(GET|POST|HEAD|PUT|DELETE|OPTIONS|PATCH)\s+([^\s"]+)\s+HTTP/[^"]+"\s+(\d{3})'
)


def preprocess(raw_path: str, out_queries: str, out_meta: str) -> None:
    if not os.path.exists(raw_path):
        sys.exit(f"Error: raw log file not found at {raw_path}")

    total_lines = 0
    matched_lines = 0
    status_counts = collections.Counter()
    method_counts = collections.Counter()

    key_map = {}
    queries = []
    freq = collections.Counter()

    with open(raw_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            total_lines += 1
            m = LOG_RE.search(line)
            if not m:
                continue
            matched_lines += 1
            method, raw_url, status_str = m.group(1), m.group(2), m.group(3)
            status = int(status_str)
            method_counts[method] += 1
            status_counts[status] += 1

            if method != "GET" or status != 200:
                continue

            # Strip query string and normalize multiple slashes
            path = raw_url.split("?", 1)[0]
            path = re.sub(r"/{2,}", "/", path)
            if not path:
                path = "/"

            if path not in key_map:
                key_map[path] = len(key_map)
            key_id = key_map[path]
            queries.append(key_id)
            freq[key_id] += 1

    n = len(key_map)
    q = len(queries)
    top_20_count = max(1, n // 5)
    top_20_hits = sum(cnt for _, cnt in freq.most_common(top_20_count))
    top_10_count = max(1, n // 10)
    top_10_hits = sum(cnt for _, cnt in freq.most_common(top_10_count))
    singletons = sum(1 for cnt in freq.values() if cnt == 1)

    os.makedirs(os.path.dirname(out_queries), exist_ok=True)
    with open(out_queries, "w", encoding="utf-8") as f:
        f.write(f"{n} {q}\n")
        for key_id in queries:
            f.write(f"{key_id}\n")

    inv_map = {v: k for k, v in key_map.items()}
    meta_lines = [
        "Public Access Trace Metadata",
        "============================",
        "Source: Elastic Examples — Apache HTTP Access Logs (Apache 2.0 License)",
        "URL: https://github.com/elastic/examples/blob/master/Common%20Data%20Formats/apache_logs/apache_logs",
        "Privacy: Client IPs, referrers, and User-Agent fields were stripped during preprocessing.",
        "Filter: HTTP method == GET and HTTP status == 200; query strings stripped.",
        "Mapping: Distinct normalized URL paths mapped to integer IDs 0..n-1 by first appearance.",
        "",
        f"Total raw log lines:        {total_lines}",
        f"Valid HTTP log lines:       {matched_lines}",
        f"Filtered GET 200 queries:   {q}",
        f"Unique resources (n):       {n}",
        f"Singleton resources (f=1):  {singletons} ({100.0 * singletons / max(1, n):.2f}% of keys)",
        f"Top 10% keys ({top_10_count}) share:  {top_10_hits}/{q} ({100.0 * top_10_hits / max(1, q):.2f}% of queries)",
        f"Top 20% keys ({top_20_count}) share:  {top_20_hits}/{q} ({100.0 * top_20_hits / max(1, q):.2f}% of queries)",
        "",
        "Top 10 Most Requested Resources (anonymized key -> count, share, path):",
    ]
    for key_id, cnt in freq.most_common(10):
        meta_lines.append(
            f"  key={key_id:4d} | count={cnt:4d} ({100.0 * cnt / q:5.2f}%) | {inv_map[key_id]}"
        )

    meta_text = "\n".join(meta_lines) + "\n"
    with open(out_meta, "w", encoding="utf-8") as f:
        f.write(meta_text)

    print(meta_text)
    print(f"Wrote {out_queries} ({n} unique keys, {q} queries)")
    print(f"Wrote {out_meta}")


if __name__ == "__main__":
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    preprocess(
        os.path.join(base, "data", "apache_logs_raw.txt"),
        os.path.join(base, "data", "apache_trace_queries.txt"),
        os.path.join(base, "data", "apache_trace_metadata.txt"),
    )
