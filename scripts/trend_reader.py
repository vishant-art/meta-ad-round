#!/usr/bin/env python3
"""Print each ad set's daily trend and a plain one-line read.

Input: a CSV with one row per ad set per day. Required columns:
  date (YYYY-MM-DD), adset_id, adset_name, spend, purchases, revenue
Optional columns:
  budget        daily budget that day (used for the "spent full budget" check)
  store_sales   store sales credited to this ad set that day, if you have them

The ratio column uses store_sales when present, otherwise Meta revenue.
The account-level judge (store sales / Meta spend) is computed outside this
script, because store sales rarely split cleanly by ad set.

Usage:
  python3 trend_reader.py daily.csv
  python3 trend_reader.py daily.csv --target 4.5 --min-purchases 8
  python3 trend_reader.py daily.csv --exclude-today 2026-01-15

Only the standard library is used.
"""
import argparse
import csv
import sys
from collections import defaultdict


def ratio(rev, spend):
    return rev / spend if spend > 0 else 0.0


def shape(values):
    """Label the direction of a short series of daily ratios."""
    v = [x for x in values if x is not None]
    if len(v) < 3:
        return "too little data"
    diffs = [b - a for a, b in zip(v, v[1:])]
    ups = sum(1 for d in diffs if d > 0)
    downs = sum(1 for d in diffs if d < 0)
    signs = [1 if d > 0 else -1 if d < 0 else 0 for d in diffs]
    flips = sum(1 for a, b in zip(signs, signs[1:]) if a and b and a != b)
    if downs == len(diffs):
        return "falling every day"
    if ups == len(diffs):
        return "rising every day"
    if flips >= len(diffs) - 1 and len(diffs) >= 3:
        return "zig-zag"
    if diffs[-1] > 0 and downs >= 1 and diffs[-2:-1] and diffs[-2] < 0:
        return "dipped, recovering"
    if v[-1] > v[0]:
        return "rising overall"
    if v[-1] < v[0]:
        return "falling overall"
    return "flat"


def window(days, n):
    sub = days[-n:]
    s = sum(d["spend"] for d in sub)
    p = sum(d["purchases"] for d in sub)
    r = sum(d["rev"] for d in sub)
    return s, p, ratio(r, s)


def read_line(name, w7, w3, w1, shp, full_budget, target, min_p):
    s7, p7, r7 = w7
    s3, p3, r3 = w3
    s1, p1, r1 = w1
    if p3 >= min_p and r3 >= target and full_budget:
        return "raise candidate: strong 3d, enough purchases, spent full budget"
    if r3 >= target and p3 >= min_p and not full_budget:
        return "strong but budget is not the limit: hold budget"
    if r3 >= target and p3 < min_p:
        return f"strong but only {p3} purchases in 3d: hold, judge on 7d"
    if r7 < target and r3 < target and shp.startswith("falling"):
        return "weak on 7d and 3d and falling: trim or pause (check ads inside first)"
    if r1 < target and r3 >= target:
        return "one weak day inside a good 3d: hold"
    if shp == "zig-zag":
        return "zig-zag: trim to steady, do not pause"
    if shp == "dipped, recovering":
        return "down then recovering: hold or small trim"
    if r7 < target and r3 < target:
        return "weak on 7d and 3d: trim, re-check tomorrow"
    return "mixed: hold and re-check"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv")
    ap.add_argument("--target", type=float, default=4.5, help="target ratio (example default 4.5)")
    ap.add_argument("--min-purchases", type=int, default=8, help="purchases in 3 days needed before a raise")
    ap.add_argument("--full-budget", type=float, default=0.9, help="share of budget spent yesterday that counts as full")
    ap.add_argument("--exclude-today", default=None, help="date to drop as a partial day")
    a = ap.parse_args()

    rows = defaultdict(list)
    names = {}
    with open(a.csv, newline="") as f:
        for r in csv.DictReader(f):
            if a.exclude_today and r["date"] == a.exclude_today:
                continue
            key = r["adset_id"]
            names[key] = r.get("adset_name", key)
            rev = r.get("store_sales") or r.get("revenue") or 0
            rows[key].append({
                "date": r["date"],
                "spend": float(r["spend"] or 0),
                "purchases": int(float(r["purchases"] or 0)),
                "rev": float(rev),
                "budget": float(r["budget"]) if r.get("budget") else None,
            })

    if not rows:
        print("No rows read. Check the CSV columns.", file=sys.stderr)
        sys.exit(1)

    for key, days in rows.items():
        days.sort(key=lambda d: d["date"])
        daily = [ratio(d["rev"], d["spend"]) if d["spend"] > 0 else None for d in days]
        last = days[-1]
        full = bool(last["budget"]) and last["spend"] >= a.full_budget * last["budget"]
        w7, w3, w1 = window(days, 7), window(days, 3), window(days, 1)
        shp = shape(daily[-5:])
        print(f"{names[key]}  (id {key})")
        print("  day      " + "  ".join(d["date"][5:] for d in days[-7:]))
        print("  spend    " + "  ".join(f"{d['spend']:>5.0f}" for d in days[-7:]))
        print("  purch    " + "  ".join(f"{d['purchases']:>5d}" for d in days[-7:]))
        print("  ratio    " + "  ".join(f"{x:>5.2f}" if x is not None else "    -" for x in daily[-7:]))
        print(f"  7d {w7[2]:.2f} ({w7[1]} purch)  3d {w3[2]:.2f} ({w3[1]} purch)  last day {w1[2]:.2f}")
        used = f"{last['spend'] / last['budget']:.0%}" if last["budget"] else "unknown"
        print(f"  shape: {shp}; budget used last day: {used}")
        print(f"  read: {read_line(names[key], w7, w3, w1, shp, full, a.target, a.min_purchases)}")
        print()


if __name__ == "__main__":
    main()
