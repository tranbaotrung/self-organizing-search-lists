#!/usr/bin/env python3
"""
Exact Python mirror of real_trace_experiment.cpp (same 64-bit xorshift64* Rng,
same seed 20261222, same list operations) plus dependency-free SVG chart
generator for the learned cost curve over time.
"""

import collections
import os
import sys

MASK64 = (1 << 64) - 1


class Rng:
    def __init__(self, seed: int):
        self.state = seed if seed != 0 else 88172645463325252

    def next(self) -> int:
        s = self.state
        s = (s ^ (s >> 12)) & MASK64
        s = (s ^ ((s << 25) & MASK64)) & MASK64
        s = (s ^ (s >> 27)) & MASK64
        self.state = s
        return (s * 2685821657736338717) & MASK64

    def next_int(self, bound: int) -> int:
        return self.next() % bound


def make_shuffled_keys(n: int, rng: Rng):
    arr = list(range(n))
    for i in range(n - 1, 0, -1):
        j = rng.next_int(i + 1)
        arr[i], arr[j] = arr[j], arr[i]
    return arr


def render_svg(rows, out_svg: str) -> None:
    width, height = 960, 520
    pad_l, pad_r, pad_t, pad_b = 80, 40, 60, 75
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b

    max_x = max(r[0] for r in rows)
    max_y = max(max(r[1], r[2], r[3], r[4]) for r in rows)
    y_top = int(((max_y // 100) + 1) * 100)

    def sx(x):
        return pad_l + (x / max_x) * plot_w

    def sy(y):
        return pad_t + plot_h - (y / y_top) * plot_h

    def polyline(col_idx):
        return " ".join(f"{sx(r[0]):.1f},{sy(r[col_idx]):.1f}" for r in rows)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>',
        '  text { font-family: "Segoe UI", Arial, sans-serif; fill: #222222; }',
        '  .title { font-size: 18px; font-weight: 700; }',
        '  .subtitle { font-size: 12px; fill: #555555; }',
        '  .axis-label { font-size: 13px; font-weight: 600; }',
        '  .tick { font-size: 11px; fill: #444444; }',
        '  .legend { font-size: 12px; }',
        '</style>',
        f'<text x="{width/2:.1f}" y="26" text-anchor="middle" class="title">Learned Search Cost Over Time — Public Apache HTTP Access Trace</text>',
        f'<text x="{width/2:.1f}" y="45" text-anchor="middle" class="subtitle">n = 1,212 unique resources · 9,091 GET 200 queries · 250-query windows (Elastic Examples Apache Log, Apache 2.0)</text>',
    ]

    # Horizontal grid lines & Y ticks
    y_steps = 6
    for i in range(y_steps + 1):
        val = y_top * i / y_steps
        y = sy(val)
        parts.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{pad_l+plot_w}" y2="{y:.1f}" stroke="#e5e7eb" stroke-width="1"/>')
        parts.append(f'<text x="{pad_l-10}" y="{y+4:.1f}" text-anchor="end" class="tick">{val:.0f}</text>')

    # Vertical grid lines & X ticks
    for xval in range(0, max_x + 1, 1000):
        x = sx(xval)
        parts.append(f'<line x1="{x:.1f}" y1="{pad_t}" x2="{x:.1f}" y2="{pad_t+plot_h}" stroke="#f1f5f9" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="{pad_t+plot_h+20}" text-anchor="middle" class="tick">{xval:,}</text>')

    # Axes border
    parts.append(f'<rect x="{pad_l}" y="{pad_t}" width="{plot_w}" height="{plot_h}" fill="none" stroke="#9ca3af" stroke-width="1.2"/>')

    # Curves
    series = [
        (1, "#64748b", "2.2", "Static (random init)", ""),
        (3, "#d97706", "2.2", "Transpose", ""),
        (2, "#2563eb", "2.6", "Move-To-Front (MTF)", ""),
        (4, "#16a34a", "2.0", "OPT_static (offline optimal)", 'stroke-dasharray="6,4"'),
    ]
    for idx, color, sw, label, dash in series:
        parts.append(
            f'<polyline fill="none" stroke="{color}" stroke-width="{sw}" {dash} points="{polyline(idx)}"/>'
        )

    # Axis titles
    parts.append(f'<text x="{pad_l + plot_w/2:.1f}" y="{height - 22}" text-anchor="middle" class="axis-label">Cumulative Searches Processed</text>')
    parts.append(f'<text x="22" y="{pad_t + plot_h/2:.1f}" text-anchor="middle" transform="rotate(-90 22 {pad_t + plot_h/2:.1f})" class="axis-label">Average Comparisons per Search (250-query window)</text>')

    # Legend box
    lx, ly = pad_l + plot_w - 245, pad_t + 14
    parts.append(f'<rect x="{lx}" y="{ly}" width="232" height="96" rx="6" fill="#ffffff" fill-opacity="0.93" stroke="#cbd5e1" stroke-width="1"/>')
    for i, (_, color, sw, label, dash) in enumerate(series):
        yy = ly + 20 + i * 21
        parts.append(f'<line x1="{lx+12}" y1="{yy-4}" x2="{lx+38}" y2="{yy-4}" stroke="{color}" stroke-width="{sw}" {dash}/>')
        parts.append(f'<text x="{lx+46}" y="{yy}" class="legend">{label}</text>')

    parts.append("</svg>\n")
    with open(out_svg, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


def main():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    trace_path = os.path.join(base, "data", "apache_trace_queries.txt")
    out_csv = os.path.join(base, "real_trace_cost_over_time.csv")
    out_txt = os.path.join(base, "real_trace_output.txt")
    out_svg = os.path.join(base, "real_trace_cost_over_time.svg")

    with open(trace_path, "r", encoding="utf-8") as f:
        header = f.readline().split()
        n, q = int(header[0]), int(header[1])
        queries = [int(line.strip()) for line in f if line.strip()]
    assert len(queries) == q

    freq = collections.Counter(queries)
    rng = Rng(20261222)
    initial_order = make_shuffled_keys(n, rng)
    opt_order = sorted(range(n), key=lambda k: (-freq[k], k))

    static_pos = {k: i + 1 for i, k in enumerate(initial_order)}
    opt_pos = {k: i + 1 for i, k in enumerate(opt_order)}
    mtf_list = list(initial_order)
    tr_list = list(initial_order)

    window = 250
    win_sum = [0, 0, 0, 0]
    totals = [0, 0, 0, 0]
    first1000 = [0, 0, 0, 0]
    last1000 = [0, 0, 0, 0]
    edge_span = min(1000, q)
    rows = []

    for i, key in enumerate(queries):
        cs = static_pos[key]
        co = opt_pos[key]

        im = mtf_list.index(key)
        cm = im + 1
        if im > 0:
            mtf_list.pop(im)
            mtf_list.insert(0, key)

        it = tr_list.index(key)
        ct = it + 1
        if it > 0:
            tr_list[it - 1], tr_list[it] = tr_list[it], tr_list[it - 1]

        costs = (cs, cm, ct, co)
        for k in range(4):
            totals[k] += costs[k]
            win_sum[k] += costs[k]
            if i < edge_span:
                first1000[k] += costs[k]
            if i >= q - edge_span:
                last1000[k] += costs[k]

        if (i + 1) % window == 0:
            rows.append((
                i + 1,
                win_sum[0] / window,
                win_sum[1] / window,
                win_sum[2] / window,
                win_sum[3] / window,
            ))
            win_sum = [0, 0, 0, 0]

    with open(out_csv, "w", encoding="utf-8") as f:
        f.write("searches,static_avg,mtf_avg,transpose_avg,opt_static_avg\n")
        for r in rows:
            f.write(f"{r[0]},{r[1]:.3f},{r[2]:.3f},{r[3]:.3f},{r[4]:.3f}\n")

    avg_s = totals[0] / q
    avg_m = totals[1] / q
    avg_t = totals[2] / q
    avg_o = totals[3] / q
    mtf_red = 100.0 * (avg_s - avg_m) / avg_s
    tr_red = 100.0 * (avg_s - avg_t) / avg_s
    mtf_vs_opt = avg_m / avg_o
    tr_vs_opt = avg_t / avg_o

    lines = [
        "Public Apache HTTP Access Trace Experiment",
        "Trace file: data/apache_trace_queries.txt",
        f"Unique resources (n): {n}, Total queries (q): {q}, Window: {window}, Initial-order seed: 20261222",
        "",
        "Overall average comparisons per search:",
        f"  Static (random init):  {avg_s:.3f}",
        f"  Move-To-Front (MTF):   {avg_m:.3f}  ({mtf_red:.2f}% reduction vs Static)",
        f"  Transpose:             {avg_t:.3f}  ({tr_red:.2f}% reduction vs Static)",
        f"  OPT_static (offline):  {avg_o:.3f}",
        "",
        "Quantitative Claim Verification (Sleator-Tarjan 1985 / Bentley-McGeoch 1985):",
        f"  MTF / OPT_static ratio:       {mtf_vs_opt:.4f}  "
        + ("[PASS: <= 2.0000]" if mtf_vs_opt <= 2.0 else "[EXCEEDS 2.0]"),
        f"  Transpose / OPT_static ratio: {tr_vs_opt:.4f}",
        "",
        f"Learning Curve (First {edge_span} vs Last {edge_span} queries):",
        f"  Static:     {first1000[0]/edge_span:.3f} -> {last1000[0]/edge_span:.3f}",
        f"  MTF:        {first1000[1]/edge_span:.3f} -> {last1000[1]/edge_span:.3f}",
        f"  Transpose:  {first1000[2]/edge_span:.3f} -> {last1000[2]/edge_span:.3f}",
        f"  OPT_static: {first1000[3]/edge_span:.3f} -> {last1000[3]/edge_span:.3f}",
        "",
        "Saved real_trace_cost_over_time.csv",
        "Saved real_trace_cost_over_time.svg",
    ]
    out_text = "\n".join(lines) + "\n"
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(out_text)

    render_svg(rows, out_svg)
    print(out_text)


if __name__ == "__main__":
    main()
