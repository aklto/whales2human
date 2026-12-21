"""Does a whale call before its partner leaves alone? Scorer for experiments/partner-departure-plan.md.

    python3 -I experiments/partner_departure.py --retag RETAG.csv --tags S06_DIR

Reads the S19A retagged table and S06 v2 prh depth; prints counts and locators only.
"""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = [("2014-04-29", "sw119a", "sw119b"), ("2015-03-19", "sw078a", "sw078c"),
         ("2015-03-31", "sw090a", "sw090b"), ("2015-04-01", "sw091a", "sw091b")]
CUT = {"sw078a": 35600, "sw119a": 33470, "sw119b": 31620}  # W02 release flags
SEED, NROT = 20261222, 1999
SEP, EDGE, MINSHIFT = 120.0, 150.0, 600.0


def load_codas(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != RETAG_SHA:
        raise SystemExit("retag checksum mismatch")
    want = {t for _, a, b in PAIRS for t in (a, b)}
    out = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] in want:
                n = int(float(r["nClicks"]))
                ici = [float(r[f"ICI{k}"]) for k in range(1, min(n, 10))]
                foc = int(float(r["Focal"])) if r["Focal"] not in ("", "nan", "NaN") else -1
                out[r["Tag"]].append((float(r["TsTo"]), n, ici, foc))
    return out


def offset(ca, cb):
    dts = []
    for ta, na, ia, _ in ca:
        if na < 5:
            continue
        k = min(na - 1, 9)
        for tb, nb, ib, _ in cb:
            if nb == na and all(abs(x - y) <= 0.003 for x, y in zip(ia[:k], ib[:k])):
                dts.append(ta - tb)
    if not dts:
        return None, 0
    dts = np.array(dts)
    vals, cnt = np.unique(np.floor(dts / 2), return_counts=True)
    c = (vals[np.argmax(cnt)] + 0.5) * 2
    near = dts[np.abs(dts - c) <= 1]
    return (float(np.median(near)), len(near)) if len(near) >= 5 else (None, len(near))


def onsets(tagdir, tag):
    f = sorted(Path(tagdir).glob(f"sw1?_{tag[2:]}prh*.mat"))
    if len(f) != 1:
        raise SystemExit(f"{tag}: prh file not found")
    m = loadmat(f[0], squeeze_me=True, variable_names=["p", "fs"])
    fs, p = float(m["fs"]), np.array(m["p"], float)
    if tag in CUT:
        p = p[: int(fs * (CUT[tag] - 30))]
    d = median_filter(p, 5, mode="nearest")
    out, i = [], 0
    while i < len(d):
        above = np.flatnonzero(d[i:] > 30)
        if not len(above):
            break
        j = i + above[0]
        k = j
        while k > 0 and d[k] > 10:
            k -= 1
        back = np.flatnonzero(d[j:] <= 10)
        end = j + back[0] if len(back) else len(d) - 1
        if np.nanmax(d[j:end + 1]) >= 100:
            out.append(k / fs)
        i = end + 1
    return np.array(out), len(d) / fs, f[0].name


def score(codes_t, tau, pre):
    return int(np.sum((codes_t >= tau - pre) & (codes_t <= tau + 30)))


def eligible(events, others, lo, hi):
    ok = (events >= lo + EDGE) & (events <= hi - EDGE)
    if len(others):
        ok &= np.min(np.abs(events[:, None] - others[None, :]), axis=1) >= SEP
    return events[ok]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    codas = load_codas(a.retag)
    rng = np.random.default_rng(SEED)
    units = []  # one per directed pair: (date, caller, departer, codas_t, own_on, partner_on_on_caller_clock, lo, hi)
    print("## Inputs and alignment")
    on, dur = {}, {}
    for date, x, y in PAIRS:
        for t in (x, y):
            on[t], dur[t], name = onsets(a.tags, t)
            print(f"{date} {t} {name}: {len(on[t])} deep-dive onsets, record {dur[t]:.0f} s")
        o, n = offset(codas[x], codas[y])  # t_x - t_y
        print(f"{date} offset {x}-{y} = {o} s from {n} matched codas")
        for A, B, off in ((x, y, o), (y, x, -o)):
            ft = np.array(sorted(t for t, _, _, f in codas[A] if f == 1))
            lo = max(ft.min(), off + 0.0)           # B's record starts at B time 0 = A time off
            hi = min(ft.max(), off + dur[B])
            units.append((date, A, B, ft, on[A], on[B] + off, lo, hi))

    def stat(which, pre, shifts=None):
        tot, n, per_date = 0, 0, defaultdict(lambda: [0, 0])
        rows = []
        for i, (date, A, B, ft, oa, ob, lo, hi) in enumerate(units):
            ev, oth = (ob, oa) if which == "partner" else (oa, ob)
            if shifts is not None:  # rotate only the events that lie inside the window
                L = hi - lo
                ev = ev[(ev >= lo) & (ev <= hi)]
                ev = lo + np.mod(ev - lo + shifts[i], L)
            e = eligible(ev, oth, lo, hi)
            for tau in e:
                s = score(ft, tau, pre)
                tot += s
                n += 1
                per_date[date][0] += s
                per_date[date][1] += 1
                if shifts is None:
                    lag = float(np.min(np.abs(oth - tau))) if len(oth) else math.inf
                    rows.append((date, A, B, tau, s, lag))
        return (tot / n if n else math.nan), n, per_date, rows

    def draw():
        sh = []
        for (_, _, _, _, _, _, lo, hi) in units:
            L = hi - lo
            sh.append(rng.uniform(MINSHIFT, L - MINSHIFT) if L > 2 * MINSHIFT else 0.0)
        return sh

    for pre in (120.0, 60.0):
        tag = "PRIMARY" if pre == 120 else "SENSITIVITY (60 s pre-window, no decision)"
        print(f"\n# {tag}")
        res = {}
        for which in ("control", "partner"):
            S, n, pdate, rows = stat(which, pre)
            nulls, pdn = [], defaultdict(list)
            for _ in range(NROT):
                v, _, pd_, _ = stat(which, pre, draw())
                nulls.append(v)
                for d, (s_, n_) in pd_.items():
                    if n_:
                        pdn[d].append(s_ / n_)
            nulls = np.array([v for v in nulls if np.isfinite(v)])
            p = (1 + np.sum(nulls >= S)) / (1 + len(nulls))
            label = "A's own solo departures (positive control)" if which == "control" else "B's solo departures (A calling)"
            print(f"\n## {label}")
            print(f"events {n}; mean codas in window {S:.3f}; null mean {nulls.mean():.3f}; ratio {S / nulls.mean():.2f}; p {p:.4f}")
            above = 0
            for d, (s_, n_) in sorted(pdate.items()):
                med = float(np.median(pdn[d])) if pdn[d] else math.nan
                m = s_ / n_ if n_ else math.nan
                above += int(n_ > 0 and m > med)
                print(f"  {d}: {s_} codas / {n_} events = {m:.2f}; null median {med:.2f}")
            print(f"  dates above their null median: {above}")
            if pre == 120:
                for r in rows:
                    print(f"    {r[0]} caller {r[1]} departer {r[2]} onset {r[3]:.1f} s (caller clock) codas {r[4]} lag to other's onset {r[5]:.0f} s")
            res[which] = (S, n, p, nulls.mean(), above, len({d for d, (_, n_) in pdate.items() if n_}), pdate)
        if pre == 120:
            S, n, p, nm, above, ndates, pdate = res["partner"]
            cp = res["control"][2]
            if n < 8 or ndates < 3:
                v = "INSUFFICIENT"
            elif cp >= 0.05:
                v = "INCONCLUSIVE (positive control failed)"
            elif p < 0.05 and S >= 2 * nm and above >= 2:
                v = "PARTNER-DEPARTURE CALLING SUPPORTED"
            elif p >= 0.20 or S < 1.25 * nm:
                v = "NOT SUPPORTED"
            else:
                v = "INCONCLUSIVE"
            print(f"\nVERDICT: {v}")
            big = max(pdate, key=lambda d: pdate[d][1])
            s2 = sum(v_[0] for d, v_ in pdate.items() if d != big)
            n2 = sum(v_[1] for d, v_ in pdate.items() if d != big)
            print(f"Without {big}: {s2}/{n2} = {s2 / n2 if n2 else math.nan:.3f} codas per solo partner departure")
            # shared departures, descriptive
            sh = []
            for (date, A, B, ft, oa, ob, lo, hi) in units:
                for tau in ob:
                    if lo + EDGE <= tau <= hi - EDGE and len(oa) and np.min(np.abs(oa - tau)) < SEP:
                        sh.append(score(ft, tau, pre))
            print(f"Shared departures (descriptive): {len(sh)} events, mean {np.mean(sh) if sh else math.nan:.3f} codas")


if __name__ == "__main__":
    main()
