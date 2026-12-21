"""Independent recount for the coincident-starts test.

Written separately from coincident_starts.py: pandas, brute-force pair
differences, its own parser, screens and rotation (different seed). It
recounts the decisive numbers: pairs with |l| < 50 ms and in the two
100 ms flanks, the rotation expectation, and the same after dropping
other-voice codas that share a click (<= 1 ms) with a wearer coda.

Usage: python3 -I experiments/coincident_starts_check.py RETAG_CSV
"""

import sys

import numpy as np
import pandas as pd

TOL = 0.002


def main(path):
    d = pd.read_csv(path, low_memory=False)
    d = d.copy()
    d["line"] = np.arange(len(d)) + 2
    d["day"] = d["Date"].str.replace("מרץ", "03").str.replace("מאי", "05")
    d["day"] = d["day"].str.slice(6, 10) + "-" + d["day"].str.slice(3, 5) + "-" + d["day"].str.slice(0, 2)
    ici = d[["ICI%d" % k for k in range(1, 41)]].fillna(0).to_numpy()
    d["rhythm"] = [tuple(ici[i, : int(n) - 1]) for i, n in enumerate(d["nClicks"])]
    d["clicks"] = [r + np.concatenate([[0], np.cumsum(g)]) for r, g in zip(d["TsTo"], d["rhythm"])]
    d = d[d["Focal"].notna()].copy()
    d = d[d.groupby("Tag")["Focal"].transform("max") == 1].copy()

    def same(a, b):
        return len(a) == len(b) and all(abs(x - y) <= TOL for x, y in zip(a, b))

    # cross-tag flag for wearer rows: same click count and gaps on another tag that day
    flag = set()
    for day, g in d.groupby("day"):
        recs = list(g.itertuples())
        for w in recs:
            if w.Focal != 1:
                continue
            if any(x.Tag != w.Tag and x.nClicks == w.nClicks and same(x.rhythm, w.rhythm) for x in recs):
                flag.add(w.line)
    # same-tag echo: other row within 1 s of a wearer row with same rhythm
    echo, shared = set(), set()
    for (tag, rec), g in d.groupby(["Tag", "REC"]):
        W = g[g.Focal == 1]
        for o in g[g.Focal == 0].itertuples():
            for w in W.itertuples():
                if abs(w.TsTo - o.TsTo) < 1 and w.nClicks == o.nClicks and same(w.rhythm, o.rhythm):
                    echo.add(o.line)
                if np.min(np.abs(np.subtract.outer(w.clicks, o.clicks))) <= 0.001:
                    shared.add(o.line)
    print("cross-flagged wearer rows %d, echo others %d, shared-click others %d" % (len(flag), len(echo), len(shared)))

    rng = np.random.default_rng(777)

    def tally(drop):
        obs = np.zeros(3)
        rot = np.zeros((999, 3))
        for (tag, rec), g in d.groupby(["Tag", "REC"]):
            g = g[~g.line.isin(echo | drop)].sort_values("TsTo")
            t = g.TsTo.to_numpy()
            cid = np.concatenate([[0], np.cumsum(np.diff(t) > 30)])
            for c in np.unique(cid):
                gc = g[cid == c]
                W = gc[(gc.Focal == 1) & ~gc.line.isin(flag)].TsTo.to_numpy()
                O = gc[gc.Focal == 0].TsTo.to_numpy()
                if len(W) == 0 or len(O) == 0:
                    continue
                s0, L = gc.TsTo.min(), gc.TsTo.max() - gc.TsTo.min() + 1.0

                def bins(Ov):
                    l = np.subtract.outer(W, Ov).ravel()
                    return np.array([((l >= -0.15) & (l < -0.05)).sum(),
                                     ((l >= -0.05) & (l < 0.05)).sum(),
                                     ((l >= 0.05) & (l < 0.15)).sum()])
                obs += bins(O)
                u = rng.uniform(0, L, 999)
                for j in range(999):
                    rot[j] += bins(s0 + np.mod(O - s0 + u[j], L))
        E = rot.mean(axis=0)
        p = (1 + (rot[:, 1] >= obs[1]).sum()) / 1000
        print("  flank- O %d E %.2f | C0 O %d E %.2f O/E %.3f p_upper %.3f | flank+ O %d E %.2f"
              % (obs[0], E[0], obs[1], E[1], obs[1] / E[1], p, obs[2], E[2]))

    print("frozen screens:")
    tally(set())
    print("plus shared-click screen:")
    tally(shared)


if __name__ == "__main__":
    main(sys.argv[1])
