"""Independent recount for experiments/companion-state-plan.md (no import from companion_state.py).

Recounts (1) the decisive P1 cell, caller level while a tagged partner descends,
over every focal coda with both states defined, and (2) the P2 counts. Uses a
different offset estimator (median of all matched differences within 2 s of
their overall median) and pandas/numpy throughout.

    python3 -I experiments/companion_state_check.py RETAG.csv S06_DIR
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat
from scipy.ndimage import median_filter

retag, tagdir = sys.argv[1], Path(sys.argv[2])
DAYS = [["sw106a", "sw106b"], ["sw119a", "sw119b"], ["sw078a", "sw078b", "sw078c"],
        ["sw090a", "sw090b"], ["sw091a", "sw091b"], ["sw100a", "sw100b"], ["sw133a", "sw133b"]]
CUT = {"sw078a": 35600, "sw106a": 30655, "sw106b": 32175, "sw119a": 33470, "sw119b": 31620}

df = pd.read_csv(retag, low_memory=False)
df = df[df.Tag.isin([t for d in DAYS for t in d])].copy()
ici = df[[f"ICI{k}" for k in range(1, 10)]].astype(float).to_numpy()
df["n"] = df.nClicks.astype(int)
s4 = ici[:, :4].sum(1)
frac = ici[:, :4] / s4[:, None]
df["reg"] = ((frac >= 0.2) & (frac <= 0.3)).all(1).astype(int)
df.loc[df.n < 5, "reg"] = -1
df["key"] = [tuple(np.round(r[: min(n - 1, 9)], 3)) for r, n in zip(ici, df.n)]


def track(tag):
    f = next(tagdir.glob(f"sw1?_{tag[2:]}prh*.mat"))
    m = loadmat(f, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    fs, p, pi = float(m["fs"]), np.array(m["p"], float), np.degrees(np.array(m["pitch"], float))
    if tag in CUT:
        p, pi = p[: int(fs * (CUT[tag] - 30))], pi[: int(fs * (CUT[tag] - 30))]
    p[0] = p[1]
    d = np.roll(median_filter(p, 5, mode="nearest"), 2)
    d[:4] = np.nan
    return fs, d, pi


T = {t: track(t) for d in DAYS for t in d}
# 133b reads +0.6 deg at its steepest descent; the scorer flips its sign. Do the same here.
SIGN = {t: (-1 if t == "sw133b" else 1) for t in T}


def st(tag, t):
    fs, d, pi = T[tag]
    i1, i0 = int(np.floor(fs * t)), int(np.floor(fs * (t - 5)))
    if i0 < 4 or i1 >= len(d) or not np.isfinite([d[i0], d[i1]]).all():
        return None
    w = SIGN[tag] * pi[i0 + 1:i1 + 1]
    if not np.isfinite(w).all():
        return None
    v, m = (d[i1] - d[i0]) / 5, w.mean()
    return "D" if (v >= 0.5 and m <= -20) else "L" if (abs(v) < 0.3 and abs(m) < 20) else "O"


def offset(a, b):
    x = df[(df.Tag == a) & (df.n >= 5)]
    y = df[(df.Tag == b) & (df.n >= 5)]
    m = x.merge(y, on=["n", "key"])
    if len(m) < 5:
        return None
    dt = m.TsTo_x - m.TsTo_y
    near = dt[(dt - dt.median()).abs() <= 2]
    return float(near.median()) if len(near) >= 5 else None


cell = {}
for day in DAYS:
    for B in day:
        fb = df[(df.Tag == B) & (df.Focal == 1) & (df.reg >= 0)]
        if fb.empty:
            continue
        lo, hi = fb.TsTo.min(), fb.TsTo.max()
        for A in day:
            if A == B:
                continue
            o = offset(A, B)
            print(f"  offset {A}-{B}: {o}")
            if o is None:
                continue
            for t, r in zip(fb.TsTo, fb.reg):
                sb, sa = st(B, t), st(A, t + o)
                if sb and sa:
                    cell.setdefault((sb, sa), []).append(r)
                    if sb != sa and "D" in (sb, sa):
                        print(f"    {B} t={t:.3f} caller {sb} partner {A} {sa} regular={r}")
print("Codas by (caller state, partner state), partner read over its whole record; no dispute screen:")
for k in sorted(cell):
    print(f"  {k}: {sum(cell[k])}/{len(cell[k])}")
print("Decisive cell (caller L, partner D):", f"{sum(cell.get(('L', 'D'), []))}/{len(cell.get(('L', 'D'), []))}")

p2 = {"D": [], "L": []}
for day in DAYS:
    for A in day:
        f = df[(df.Tag == A) & (df.Focal == 1)]
        if f.empty:
            continue
        lo, hi = f.TsTo.min(), f.TsTo.max()
        o = df[(df.Tag == A) & (df.Focal == 0) & (df.reg >= 0) & (df.TsTo >= lo) & (df.TsTo <= hi)]
        for t, r in zip(o.TsTo, o.reg):
            s = st(A, t)
            if s in p2:
                p2[s].append(r)
print(f"P2 other voices: wearer D {sum(p2['D'])}/{len(p2['D'])}, wearer L {sum(p2['L'])}/{len(p2['L'])}")
