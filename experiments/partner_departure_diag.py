"""Post hoc diagnostic for experiments/partner-departure-plan.md (written after the frozen result).

Where do a wearer's focal codas fall relative to its own deep-dive onsets? Prints, per tag,
the distribution of (coda start - nearest preceding or following onset) and the depth at each
coda start, so the failed positive control can be explained.

    python3 -I experiments/partner_departure_diag.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import importlib.util
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

spec = importlib.util.spec_from_file_location("pd", Path(__file__).with_name("partner_departure.py"))
pd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pd)

ap = argparse.ArgumentParser()
ap.add_argument("--retag", required=True)
ap.add_argument("--tags", required=True)
a = ap.parse_args()
codas = pd.load_codas(a.retag)
bins = [-1e9, -600, -120, 0, 30, 120, 300, 600, 1200, 1e9]
labels = ["<-600", "-600..-120", "-120..0", "0..30", "30..120", "120..300", "300..600", "600..1200", ">1200"]
tot = np.zeros(len(labels), int)
for _, x, y in pd.PAIRS:
    for t in (x, y):
        on, dur, name = pd.onsets(a.tags, t)
        f = sorted(Path(a.tags).glob(f"sw1?_{t[2:]}prh*.mat"))[0]
        m = loadmat(f, squeeze_me=True, variable_names=["p", "fs"])
        d = median_filter(np.array(m["p"], float), 5, mode="nearest")
        fs = float(m["fs"])
        ft = np.array(sorted(c[0] for c in codas[t] if c[3] == 1))
        rel = []
        for c in ft:
            prev = on[on <= c]
            rel.append(c - prev.max() if len(prev) else -1e8)
        h = np.histogram(rel, bins)[0]
        tot += h
        dep = d[np.clip((ft * fs).astype(int), 0, len(d) - 1)]
        print(f"{t}: {len(ft)} focal codas; time since own last deep-dive onset: "
              + ", ".join(f"{l}:{v}" for l, v in zip(labels, h) if v)
              + f"; depth at coda start median {np.median(dep):.0f} m (IQR {np.percentile(dep, 25):.0f}-{np.percentile(dep, 75):.0f})")
print("pooled:", ", ".join(f"{l}:{v}" for l, v in zip(labels, tot)))

print("\nPre-onset windows inside each tag's annotation window (first to last focal coda):")
print("codas starting in [onset-120 s, onset) and in [onset+30, onset+150 s), by voice on that tag")
agg = np.zeros(4, int)
nwin = 0
for _, x, y in pd.PAIRS:
    for t in (x, y):
        on, dur, name = pd.onsets(a.tags, t)
        foc = np.array([c[0] for c in codas[t] if c[3] == 1])
        oth = np.array([c[0] for c in codas[t] if c[3] == 0])
        lo, hi = foc.min(), foc.max()
        w = on[(on - 120 >= lo) & (on + 150 <= hi)]
        nwin += len(w)
        cnt = [sum(int(np.sum((v >= o - 120) & (v < o))) for o in w) for v in (foc, oth)] + \
              [sum(int(np.sum((v >= o + 30) & (v < o + 150))) for o in w) for v in (foc, oth)]
        agg += cnt
        print(f"  {t}: {len(w)} onsets; before: wearer {cnt[0]}, other voices {cnt[1]}; "
              f"30-150 s after: wearer {cnt[2]}, other voices {cnt[3]}")
print(f"  pooled over {nwin} onsets: before wearer {agg[0]}, other {agg[1]}; after wearer {agg[2]}, other {agg[3]}")
