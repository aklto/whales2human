#!/usr/bin/env python3
"""POST HOC, 26 December 2026, after @abarsegov's comment on #3280. No verdict depends on it.

How far does the 13.1% upper bound on the echo share (2 echoes after 46 ornamented cues) depend on treating the
cues as independent? Every cue keeps the same expected echo share p; only the dependence between cues changes.
1. Groups are independent recordings (or dates), and inside a group ANY joint distribution is allowed.
   The largest possible P(2 or fewer echoes) is found by coordinate ascent. For one group with the others fixed the
   problem is linear with one constraint (the mean), so two support points are enough. 30 random restarts.
2. Dates are independent and cues of one date are beta-binomial with correlation rho.
Written separately from @abarsegov's code. Reuses build_units of the frozen scorer unchanged.
"""
import argparse
import os
import sys
from collections import Counter

import numpy as np
from scipy.optimize import brentq
from scipy.stats import beta, betabinom

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ornament_echo as oe  # noqa: E402


def conv(x, y):
    return np.array([x[0] * y[0], x[0] * y[1] + x[1] * y[0], x[0] * y[2] + x[1] * y[1] + x[2] * y[0]])


def two_point_laws(n, p):
    """All laws on {0..n} with mean n*p and at most two support points, as P(0), P(1), P(2)."""
    m, out = n * p, []
    for a in range(n + 1):
        for b in range(a + 1, n + 1):
            if a <= m <= b:
                w, v = (b - m) / (b - a), np.zeros(3)
                if a <= 2:
                    v[a] += w
                if b <= 2:
                    v[b] += 1 - w
                out.append(v)
    return out


def worst(sizes, p, restarts=30):
    rng, best = np.random.default_rng(2612), 0.0
    laws = [two_point_laws(n, p) for n in sizes]
    for s in range(restarts):
        cur = [x[rng.integers(len(x))] if s else max(x, key=lambda v: v[0]) for x in laws]
        val = -1.0
        while True:
            for i in range(len(cur)):
                rest = np.array([1.0, 0.0, 0.0])
                for j, v in enumerate(cur):
                    if j != i:
                        rest = conv(rest, v)
                tail = np.array([rest.sum(), rest[0] + rest[1], rest[0]])
                cur[i] = max(laws[i], key=lambda v: float(v @ tail))
            new = float(cur[-1] @ tail)
            if new <= val + 1e-13:
                break
            val = new
        best = max(best, val)
    return best


def betabin(sizes, p, rho):
    a, b, d = p * (1 - rho) / rho, (1 - p) * (1 - rho) / rho, np.array([1.0])
    for n in sizes:
        d = np.convolve(d, betabinom(n, a, b).pmf(np.arange(n + 1)))
    return float(d[:3].sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--ornaments", required=True)
    a = ap.parse_args()
    units, _ = oe.build_units(oe.load_rows(a.dialogues, oe.load_labels(a.ornaments)))
    cues = [u for u in units if u["x"]]
    rec = Counter((u["date"], u["rec"]) for u in cues)
    day = Counter(u["date"] for u in cues)
    k, n = sum(u["y"] for u in cues), len(cues)
    assert (k, n) == (2, 46)
    targets = {u["Ti"] for u in units}
    print(f"cues {n}, echoes {k}; distinct cue codas {len({u['Hi'] for u in cues})}, "
          f"of which also a target of some turn {len({u['Hi'] for u in cues} & targets)}")
    print(f"recordings with cues {len(rec)}, sizes {sorted(rec.values(), reverse=True)}")
    print(f"dates with cues {len(day)}: {dict(sorted(day.items()))}; recordings of the largest date "
          f"{sum(1 for d, _ in rec if d == day.most_common(1)[0][0])}")
    print(f"independent cues: one-sided 95% upper bound {beta.ppf(0.95, k + 1, n - k):.4f}")
    rs, ds = list(rec.values()), list(day.values())
    print(f"independent recordings, any dependence inside: P(<= 2 echoes | share 0.20) is at most {worst(rs, 0.20):.4f}; "
          f"upper bound {brentq(lambda p: worst(rs, p, 8) - 0.05, 0.10, 0.60, xtol=1e-4):.3f}")
    print(f"independent dates, any dependence inside: upper bound {brentq(lambda p: worst(ds, p, 8) - 0.05, 0.10, 0.80, xtol=1e-4):.3f}")
    print(f"independent dates, beta-binomial inside: P(<= 2 | 0.20) reaches 0.05 at correlation "
          f"{brentq(lambda r: betabin(ds, 0.20, r) - 0.05, 1e-3, 0.6):.3f}")
    for rho in (0.05, 0.10, 0.20, 0.30):
        print(f"  correlation {rho:.2f}: upper bound {brentq(lambda p: betabin(ds, p, rho) - 0.05, 0.05, 0.8):.3f}")


if __name__ == "__main__":
    main()
