"""Independent recount for theories/current/partner-departure.md (no import from partner_departure.py).

Different onset rule: raw pressure, dives reaching >= 100 m, onset = last sample <= 5 m before
the first sample > 50 m. Counts all annotated codas (any voice) on the departing whale's own
tag in [onset - 120 s, onset) and [onset + 30, onset + 150 s), for onsets inside that tag's
annotation stretch (first to last focal coda).

    python3 -I experiments/partner_departure_check.py RETAG.csv S06_DIR
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.io import loadmat

df = pd.read_csv(sys.argv[1], low_memory=False)
tags = ["sw119a", "sw119b", "sw078a", "sw078c", "sw090a", "sw090b", "sw091a", "sw091b"]
cut = {"sw078a": 35600, "sw119a": 33470, "sw119b": 31620}
tot = {"before": 0, "after": 0, "onsets": 0}
for tag in tags:
    f = next(Path(sys.argv[2]).glob(f"sw1?_{tag[2:]}prh*.mat"))
    m = loadmat(f, squeeze_me=True, variable_names=["p", "fs"])
    fs, p = float(m["fs"]), np.asarray(m["p"], float)
    if tag in cut:
        p = p[: int(fs * (cut[tag] - 30))]
    deep = p > 50
    starts = np.flatnonzero(deep[1:] & ~deep[:-1]) + 1
    on = []
    for s in starts:
        nxt = np.flatnonzero(p[s:] <= 5)
        end = s + (nxt[0] if len(nxt) else len(p) - s)
        if np.nanmax(p[s:end]) >= 100:
            prev = np.flatnonzero(p[:s] <= 5)
            if len(prev):
                on.append(prev[-1] / fs)
    on = np.unique(np.round(on, 1))
    d = df[df.Tag == tag]
    foc = d[d.Focal == 1].TsTo
    lo, hi = foc.min(), foc.max()
    on = on[(on - 120 >= lo) & (on + 150 <= hi)]
    t = d.TsTo.to_numpy()
    b = sum(int(((t >= o - 120) & (t < o)).sum()) for o in on)
    a = sum(int(((t >= o + 30) & (t < o + 150)).sum()) for o in on)
    tot["before"] += b
    tot["after"] += a
    tot["onsets"] += len(on)
    print(f"{tag}: {len(on)} onsets in annotation stretch; codas (any voice) before {b}, 30-150 s after {a}")
print(tot)
