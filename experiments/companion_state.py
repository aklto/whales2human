"""Whose descent goes with a regular coda? Scorer for experiments/companion-state-plan.md.

Reads the S19A retagged table and S06 v2 10 Hz (or 12.5 Hz) prh files for
same-day tag pairs. No source rows are written out; only counts and locators.

    python3 -I experiments/companion_state.py --retag RETAG.csv --tags S06_DIR
"""
import argparse
import csv
import hashlib
import math
from collections import defaultdict
from pathlib import Path

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS_DAYS = {  # date label -> tags recorded that day with prh files
    "2014-04-16": ["sw106a", "sw106b"],
    "2014-04-29": ["sw119a", "sw119b"],
    "2015-03-19": ["sw078a", "sw078b", "sw078c"],
    "2015-03-31": ["sw090a", "sw090b"],
    "2015-04-01": ["sw091a", "sw091b"],
    "2015-04-10": ["sw100a", "sw100b"],
    "2016-05-12": ["sw133a", "sw133b"],
}
# W02 suspected release times (file seconds); stop 30 s earlier.
RELEASE = {"sw078a": 35600, "sw106a": 30655, "sw106b": 32175,
           "sw119a": 33470, "sw119b": 31620}
SEED = 20261221
NBOOT = 10000
BOUT_GAP = 60.0


def regular(row):
    if row["n"] < 5:
        return None
    g = row["ici"][:4]
    s = sum(g)
    return int(all(0.20 <= x / s <= 0.30 for x in g))


def load_retag(path):
    data = Path(path).read_bytes()
    if hashlib.sha256(data).hexdigest() != RETAG_SHA:
        raise SystemExit("retag table checksum mismatch")
    tags = {t for v in PAIRS_DAYS.values() for t in v}
    out = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            if r["Tag"] not in tags:
                continue
            n = int(float(r["nClicks"]))
            ici = []
            for k in range(1, min(n, 10)):
                v = r.get(f"ICI{k}", "")
                ici.append(float(v) if v not in ("", "NaN", "nan") else math.nan)
            out[r["Tag"]].append({
                "row": i, "tag": r["Tag"], "t": float(r["TsTo"]), "n": n, "ici": ici,
                "focal": int(float(r["Focal"])) if r["Focal"] not in ("", "NaN", "nan") else -1,
            })
    for v in out.values():
        v.sort(key=lambda c: c["t"])
    return out


def load_prh(tagdir, tag):
    import numpy as np
    from scipy.io import loadmat
    from scipy.ndimage import median_filter
    yy = "14" if tag[2:5] in ("106", "114", "119") else "16" if tag[2:5] in ("103", "115", "133", "134") else "15"
    cands = sorted(Path(tagdir).glob(f"sw{yy}_{tag[2:]}prh*.mat"))
    if len(cands) != 1:
        raise SystemExit(f"{tag}: expected one prh file, found {cands}")
    d = loadmat(cands[0], squeeze_me=True, variable_names=["p", "pitch", "fs"])
    fs = float(d["fs"])
    p = np.asarray(d["p"], float).copy()
    pitch = np.asarray(d["pitch"], float)
    if tag in RELEASE:
        cut = int(fs * (RELEASE[tag] - 30))
        p, pitch = p[:cut], pitch[:cut]
    p[0] = p[1]
    depth = np.roll(median_filter(p, 5, mode="nearest"), 2)
    depth[:4] = np.nan
    return {"fs": fs, "depth": depth, "pitch": np.degrees(pitch), "file": cands[0].name,
            "sha": hashlib.sha256(cands[0].read_bytes()).hexdigest()}


def pitch_sign(rec):
    """+1 if pitch is negative while depth increases fastest (head down), else -1."""
    import numpy as np
    fs, dep = rec["fs"], rec["depth"]
    w = int(60 * fs)
    v = np.nan_to_num(dep[w:] - dep[:-w], nan=-1e9)
    i = int(np.argmax(v))
    m = np.nanmean(rec["pitch"][i:i + w])
    return (1 if m < 0 else -1), m


def state(rec, t, sign, lo, hi):
    import numpy as np
    if not (lo <= t <= hi):
        return None
    fs = rec["fs"]
    i1, i0 = math.floor(fs * t), math.floor(fs * (t - 5))
    if i0 < 4 or i1 >= len(rec["depth"]):
        return None
    d1, d0 = rec["depth"][i1], rec["depth"][i0]
    pw = sign * rec["pitch"][i0 + 1:i1 + 1]
    if not (np.isfinite(d1) and np.isfinite(d0)) or not np.isfinite(pw).all():
        return None
    sp, pm = (d1 - d0) / 5.0, float(np.mean(pw))
    if sp >= 0.5 and pm <= -20:
        return "descent"
    if abs(sp) < 0.3 and abs(pm) < 20:
        return "level"
    return "other"


def same_coda(a, b, tol=0.003):
    if a["n"] != b["n"] or a["n"] < 5:
        return False
    k = min(a["n"] - 1, 9)
    return all(abs(x - y) <= tol for x, y in zip(a["ici"][:k], b["ici"][:k]))


def offset(ca, cb):
    """dt = t(A) - t(B) from codas recorded on both tags."""
    import numpy as np
    dts = [a["t"] - b["t"] for a in ca for b in cb if same_coda(a, b)]
    if not dts:
        return None, 0, 0.0
    dts = np.array(dts)
    bins = np.floor(dts / 2.0)
    vals, cnt = np.unique(bins, return_counts=True)
    centre = (vals[np.argmax(cnt)] + 0.5) * 2.0
    near = dts[np.abs(dts - centre) <= 1.0]
    if len(near) < 5:
        return None, len(near), 0.0
    med = float(np.median(near))
    return med, len(near), float(np.median(np.abs(near - med)))


def bouts(codas):
    b, last, k = {}, None, -1
    for c in codas:
        if last is None or c["t"] - last > BOUT_GAP:
            k += 1
        b[c["row"]] = k
        last = c["t"]
    return b


def share(items):
    return sum(i["reg"] for i in items) / len(items) if items else math.nan


def boot_diff(cases, cell1, cell0, rng):
    """Bootstrap over bouts within date; cases have date, bout, cell, reg."""
    import numpy as np
    by = defaultdict(lambda: defaultdict(list))
    for c in cases:
        by[c["date"]][c["bout"]].append(c)
    out = []
    for _ in range(NBOOT):
        s = {cell1: [0, 0], cell0: [0, 0]}
        for date, bmap in by.items():
            keys = list(bmap)
            for j in rng.integers(0, len(keys), len(keys)):
                for c in bmap[keys[j]]:
                    if c["cell"] in s:
                        s[c["cell"]][0] += c["reg"]
                        s[c["cell"]][1] += 1
        if s[cell1][1] and s[cell0][1]:
            out.append(s[cell1][0] / s[cell1][1] - s[cell0][0] / s[cell0][1])
    out = np.array(out)
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5)), len(out)


def posthoc(codas, recs, signs, windows, offs):
    """Post hoc, written after the frozen P1 returned INSUFFICIENT.

    H1. Timeline: for each aligned pair, every whole second inside both tags'
        focal windows, cross-tab B's state against A's state (no calls needed).
        Then the same restricted to seconds within 60 s of a B focal coda.
    H2. P1 with the partner's state read over its whole record (release flags
        still applied) instead of only between its first and last focal coda.
    """
    import numpy as np
    states = ["descent", "level", "other"]
    print("## H1 timeline cross-tab, seconds (rows B state, cols A state)")
    print("  Both orientations of each pair are listed; pooled 'all seconds' therefore counts each second twice.")
    tot = defaultdict(int)
    near_tot = defaultdict(int)
    for (A, B), o in sorted(offs.items()):
        if not windows.get(A) or not windows.get(B):
            continue
        lo = max(windows[B][0], windows[A][0] - o)
        hi = min(windows[B][1], windows[A][1] - o)
        if hi <= lo:
            print(f"  {B}/{A}: no overlap of focal windows")
            continue
        fb = np.array([c["t"] for c in codas[B] if c["focal"] == 1])
        tab, near = defaultdict(int), defaultdict(int)
        for t in np.arange(math.ceil(lo), math.floor(hi)):
            sb = state(recs[B], t, signs[B], *windows[B])
            sa = state(recs[A], t + o, signs[A], *windows[A])
            if sb is None or sa is None:
                continue
            tab[(sb, sa)] += 1
            tot[(sb, sa)] += 1
            if len(fb) and np.min(np.abs(fb - t)) <= 60:
                near[(sb, sa)] += 1
                near_tot[(sb, sa)] += 1
        print(f"  {B} (B) vs {A} (A), {hi - lo:.0f} s overlap: "
              + "  ".join(f"{sb[:3]}|{sa[:3]}={tab[(sb, sa)]}" for sb in states for sa in states))
        print(f"      within 60 s of a {B} focal coda: "
              + "  ".join(f"{sb[:3]}|{sa[:3]}={near[(sb, sa)]}" for sb in states for sa in states))
    for name, t in (("all overlapping seconds", tot), ("seconds within 60 s of a B focal coda", near_tot)):
        print(f"  pooled, {name}:")
        for sb in states:
            print("    B " + f"{sb:8}" + "  ".join(f"A {sa}: {t[(sb, sa)]:>6}" for sa in states))

    print("\n## H2 P1 with partner state over the whole record")
    cells = defaultdict(lambda: [0, 0])
    bouts_cell = defaultdict(set)
    for date, tags in PAIRS_DAYS.items():
        for B in tags:
            fb = [c for c in codas.get(B, []) if c["focal"] == 1]
            if not fb or not windows.get(B):
                continue
            bm = bouts(fb)
            for c in fb:
                reg = regular(c)
                if reg is None or any(math.isnan(x) for x in c["ici"][:4]):
                    continue
                sb = state(recs[B], c["t"], signs[B], *windows[B])
                if sb is None:
                    continue
                for A in tags:
                    if A == B or (A, B) not in offs:
                        continue
                    tA = c["t"] + offs[(A, B)]
                    if any(x["focal"] == 1 and abs(x["t"] - tA) <= 2 and same_coda(x, c) for x in codas.get(A, [])):
                        break
                    sa = state(recs[A], tA, signs[A], 0, len(recs[A]["depth"]) / recs[A]["fs"])
                    if sa is not None:
                        cells[(sb, sa)][0] += reg
                        cells[(sb, sa)][1] += 1
                        bouts_cell[(sb, sa)].add((date, B, bm[c["row"]]))
                        break
    for sb in states:
        print("    B " + f"{sb:8}" + "  ".join(
            f"A {sa}: {cells[(sb, sa)][0]}/{cells[(sb, sa)][1]} ({len(bouts_cell[(sb, sa)])} bouts)" for sa in states))


def main():
    import numpy as np
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--list", action="store_true", help="list every (B level, A descent) coda")
    ap.add_argument("--posthoc", action="store_true",
                    help="post hoc (added after the frozen result): whole-record partner window "
                         "and a 1 s timeline cross-tab of both wearers' states")
    a = ap.parse_args()
    codas = load_retag(a.retag)
    recs, signs, windows = {}, {}, {}
    print("## Inputs")
    for date, tags in PAIRS_DAYS.items():
        for t in tags:
            r = load_prh(a.tags, t)
            recs[t] = r
            s, m = pitch_sign(r)
            signs[t] = s
            foc = [c["t"] for c in codas.get(t, []) if c["focal"] == 1]
            hi = len(r["depth"]) / r["fs"]
            windows[t] = (min(foc), min(max(foc), hi)) if foc else None
            print(f"{date} {t} {r['file']} fs={r['fs']} sha256={r['sha']} pitch at steepest descent {m:+.1f} deg sign={s:+d} "
                  f"focal={len(foc)} window={windows[t]}")

    print("\n## Clock offsets (t_A - t_B)")
    offs = {}
    for date, tags in PAIRS_DAYS.items():
        for A in tags:
            for B in tags:
                if A >= B:
                    continue
                o, n, mad = offset(codas.get(A, []), codas.get(B, []))
                print(f"{date} {A}-{B}: offset={o} matches={n} MAD={mad:.3f}s")
                if o is not None:
                    offs[(A, B)], offs[(B, A)] = o, -o

    # Wearing windows with a 0 s pad (plan: between first and last focal coda).
    def win(t):
        w = windows.get(t)
        return w if w else (math.inf, -math.inf)

    if a.posthoc:
        posthoc(codas, recs, signs, windows, offs)
        return

    # ---------------- P1 ----------------
    cases, excl = [], defaultdict(int)
    percell_partner = defaultdict(lambda: [0, 0])
    for date, tags in PAIRS_DAYS.items():
        for B in tags:
            fb = [c for c in codas.get(B, []) if c["focal"] == 1]
            if not fb:
                continue
            bmap = bouts(fb)
            partners = [A for A in tags if A != B and (A, B) in offs]
            partners.sort(key=lambda A: -offset(codas.get(A, []), codas.get(B, []))[1])
            for c in fb:
                reg = regular(c)
                if reg is None:
                    excl["fewer than five clicks"] += 1
                    continue
                if any(math.isnan(x) for x in c["ici"][:4]):
                    excl["missing gaps"] += 1
                    continue
                sb = state(recs[B], c["t"], signs[B], *win(B))
                if sb is None:
                    excl["caller state undefined"] += 1
                    continue
                chosen = None
                disputed = False
                for A in partners:
                    tA = c["t"] + offs[(A, B)]
                    if any(x["focal"] == 1 and abs(x["t"] - tA) <= 2 and same_coda(x, c) for x in codas.get(A, [])):
                        disputed = True
                        break
                    sa = state(recs[A], tA, signs[A], *win(A))
                    if sa is not None:
                        percell_partner[(B, A, sb, sa)][0] += reg
                        percell_partner[(B, A, sb, sa)][1] += 1
                        if chosen is None:
                            chosen = (A, sa)
                if disputed:
                    excl["disputed credit"] += 1
                    continue
                if chosen is None:
                    excl["no partner state"] += 1
                    continue
                cases.append({"date": date, "B": B, "A": chosen[0], "bout": (B, bmap[c["row"]]),
                              "row": c["row"], "t": c["t"], "sb": sb, "sa": chosen[1], "reg": reg,
                              "cell": f"{sb}|{chosen[1]}"})

    print("\n## P1 exclusions")
    for k, v in excl.items():
        print(f"  {k}: {v}")
    print(f"  scored codas: {len(cases)} in {len({c['bout'] for c in cases})} bouts")

    print("\n## P1 2x2 (caller B state | partner A state): regular / codas")
    states = ["descent", "level", "other"]
    print("B\\A      " + "  ".join(f"{s:>12}" for s in states))
    for sb in states:
        row = []
        for sa in states:
            it = [c for c in cases if c["sb"] == sb and c["sa"] == sa]
            row.append(f"{sum(i['reg'] for i in it):>4}/{len(it):<4}({share(it):.2f})" if it else f"{'0/0':>12}")
        print(f"{sb:8} " + "  ".join(row))

    print("\n## Per date (B level: A descent vs A level; B descent & A level)")
    for date in PAIRS_DAYS:
        it = [c for c in cases if c["date"] == date]
        def f(sb, sa):
            x = [c for c in it if c["sb"] == sb and c["sa"] == sa]
            return f"{sum(i['reg'] for i in x)}/{len(x)}"
        print(f"{date}: Blev&Ades {f('level','descent')}  Blev&Alev {f('level','level')}  "
              f"Bdes&Alev {f('descent','level')}  Bdes&Ades {f('descent','descent')}")

    print("\n## Per directed partner (B, A): B-level&A-descent / B-level&A-level / B-descent&A-level")
    for (B, A) in sorted({(k[0], k[1]) for k in percell_partner}):
        g = lambda sb, sa: "{}/{}".format(*percell_partner.get((B, A, sb, sa), [0, 0]))
        print(f"  {B} vs {A}: {g('level','descent')}  {g('level','level')}  {g('descent','level')}")

    rng = np.random.default_rng(SEED)
    c1 = [c for c in cases if c["cell"] == "level|descent"]
    c0 = [c for c in cases if c["cell"] == "level|level"]
    D = share(c1) - share(c0)
    nb, nd = len({c["bout"] for c in c1}), len({c["date"] for c in c1})
    print(f"\n## P1 primary\n(B level, A descent): {sum(i['reg'] for i in c1)}/{len(c1)} codas, {nb} bouts, {nd} dates")
    print(f"(B level, A level):   {sum(i['reg'] for i in c0)}/{len(c0)} codas")
    if len(c1) < 20 or nb < 4 or nd < 2:
        verdict = "INSUFFICIENT"
        lo = hi = math.nan
    else:
        lo, hi, nrep = boot_diff(cases, "level|descent", "level|level", rng)
        if D >= 0.20 and lo > 0:
            verdict = "PARTNER EFFECT SUPPORTED"
        elif hi < 0.20:
            verdict = "PARTNER EFFECT NOT SUPPORTED"
        else:
            verdict = "INCONCLUSIVE"
    print(f"D = {D:+.3f}  95% bout-within-date bootstrap [{lo:+.3f}, {hi:+.3f}]  -> {verdict}")

    e1 = [c for c in cases if c["cell"] == "descent|level"]
    E = share(e1) - share(c0)
    elo, ehi, _ = boot_diff(cases, "descent|level", "level|level", np.random.default_rng(SEED + 1)) if e1 and c0 else (math.nan, math.nan, 0)
    print(f"E (own state) = {E:+.3f}  [{elo:+.3f}, {ehi:+.3f}]  ({sum(i['reg'] for i in e1)}/{len(e1)} vs "
          f"{sum(i['reg'] for i in c0)}/{len(c0)})")

    # Largest-contributing date removed (by codas in the B-level & A-descent cell).
    if c1:
        cnt = defaultdict(int)
        for c in c1:
            cnt[c["date"]] += 1
        big = max(cnt, key=cnt.get)
        r1 = [c for c in c1 if c["date"] != big]
        r0 = [c for c in c0 if c["date"] != big]
        print(f"Without {big}: D = {share(r1) - share(r0):+.3f} ({sum(i['reg'] for i in r1)}/{len(r1)} vs "
              f"{sum(i['reg'] for i in r0)}/{len(r0)})")

    if a.list:
        print("\n## Every (B level, A descent) coda: tag, retag CSV row, TsTo, partner, regular")
        for c in c1:
            print(f"  {c['B']} row {c['row']} t={c['t']:.3f} partner {c['A']} regular={c['reg']}")

    # ---------------- P2 ----------------
    p2 = []
    for date, tags in PAIRS_DAYS.items():
        for A in tags:
            other = [c for c in codas.get(A, []) if c["focal"] == 0]
            bmap = bouts(other)
            for c in other:
                reg = regular(c)
                if reg is None or any(math.isnan(x) for x in c["ici"][:4]):
                    continue
                s = state(recs[A], c["t"], signs[A], *win(A))
                if s in ("descent", "level"):
                    p2.append({"date": date, "bout": (A, bmap[c["row"]]), "cell": s, "reg": reg})
    q1 = [c for c in p2 if c["cell"] == "descent"]
    q0 = [c for c in p2 if c["cell"] == "level"]
    lo2, hi2, _ = boot_diff(p2, "descent", "level", np.random.default_rng(SEED + 2))
    print(f"\n## P2 other-voice codas by the wearer's own state (pairs-day tags only)")
    print(f"wearer descent: {sum(i['reg'] for i in q1)}/{len(q1)} ({share(q1):.2f}); "
          f"wearer level: {sum(i['reg'] for i in q0)}/{len(q0)} ({share(q0):.2f}); "
          f"diff {share(q1) - share(q0):+.3f} [{lo2:+.3f}, {hi2:+.3f}]; "
          f"bouts {len({c['bout'] for c in q1})} vs {len({c['bout'] for c in q0})}")


if __name__ == "__main__":
    main()
