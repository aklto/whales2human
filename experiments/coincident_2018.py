"""Holdout of the coincident-starts rule on the May 2018 tags (S04).

Plan: experiments/coincident-2018-plan.md (frozen before scoring).
Self-contained: it reimplements the frozen S19A rule, and `--s19a` must
reproduce the S19A frozen numbers before S04 is scored.

Usage:
  python3 -I experiments/coincident_2018.py --s19a RETAG_CSV
  python3 -I experiments/coincident_2018.py --s04 S04_DIR
"""

import argparse
import csv
import glob
import math
import os

import numpy as np

SEED, N_ROT, N_BOOT = 20261221, 999, 2000
JIT_SEED, N_JIT, JIT = 20261228, 999, 0.5
GAP_S, ECHO_S, TOL, SHARED_TOL, IPI_NEAR = 30.0, 1.0, 0.002, 0.001, 0.1
WIN = {"C0": (-0.050, 0.050), "R+": (0.050, 1.0), "R-": (-1.0, -0.050),
       "C0@25": (-0.025, 0.025), "R+@25": (0.025, 1.0), "R-@25": (-1.0, -0.025),
       "C0@100": (-0.100, 0.100), "R+@100": (0.100, 1.0), "R-@100": (-1.0, -0.100),
       "F-": (-0.150, -0.050), "F+": (0.050, 0.150)}
for k in range(24):
    lo = -0.300 + 0.025 * k
    WIN["bin%+04d" % round(lo * 1000)] = (lo, lo + 0.025)
NAMES = list(WIN)


# --------------------------------------------------------------- loaders

def load_s19a(path):
    heb = {"מרץ": "03", "מאי": "05"}
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh)):
            f = r["Focal"].strip()
            n = int(float(r["nClicks"]))
            d = r["Date"].split("-")
            ipis = []
            for k in range(1, 41):
                try:
                    v = float(r.get("IPI%d" % k, ""))
                except ValueError:
                    continue
                if v > 0 and not math.isnan(v):
                    ipis.append(v)
            rows.append(dict(line=i + 2, tag=r["Tag"], rec=r["REC"], t=float(r["TsTo"]),
                             focal=None if f == "" else int(float(f)), n=n,
                             icis=[float(r["ICI%d" % k] or 0) for k in range(1, 41)][: max(n - 1, 0)],
                             ipi=float(np.median(ipis)) if ipis else None,
                             date="%s-%s-%s" % (d[2], heb.get(d[1], d[1]), d[0])))
    return rows


def load_s04(folder):
    import xlrd
    date = {"sw140a": "2018-05-20", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
    rows = []
    for p in sorted(glob.glob(os.path.join(folder, "sw1*_Coda_*.xls"))):
        stem = os.path.splitext(os.path.basename(p))[0]
        tag = stem.split("_")[0]
        sh = xlrd.open_workbook(p).sheet_by_index(0)
        for j in range(1, sh.nrows):
            v = sh.row_values(j)
            if v[1] not in (0, 1, 0.0, 1.0):
                continue
            toa = [float(x) for x in v[4:] if x != ""]
            if not toa:
                continue
            try:
                ipi = float(v[3])
            except (TypeError, ValueError):
                ipi = None
            rows.append(dict(line=j + 1, tag=tag, rec=stem, t=toa[0], focal=int(v[1]),
                             n=int(v[0]), icis=list(np.diff(toa)), ipi=ipi, date=date[tag],
                             toa=toa))
    return rows


# --------------------------------------------------------------- screens

def same(a, b):
    return (a["n"] == b["n"] and len(a["icis"]) == len(b["icis"])
            and all(abs(x - y) <= TOL for x, y in zip(a["icis"], b["icis"])))


def clicks(r):
    return r["t"] + np.concatenate([[0.0], np.cumsum(r["icis"])])


def shared_lines(rows):
    out = set()
    by = {}
    for r in rows:
        if r["focal"] is not None:
            by.setdefault((r["tag"], r["rec"]), []).append(r)
    for rr in by.values():
        W = [(w, clicks(w)) for w in rr if w["focal"] == 1]
        for o in rr:
            if o["focal"] != 0:
                continue
            co = clicks(o)
            for w, cw in W:
                if cw[-1] + 0.01 < co[0] or co[-1] + 0.01 < cw[0]:
                    continue
                if np.min(np.abs(cw[:, None] - co[None, :])) <= SHARED_TOL:
                    out.add((o["tag"], o["rec"], o["line"]))
                    break
    return out


def prepare(rows, unit, cross_screen=True, ipi_screen=False, drop=frozenset(), drop_recs=()):
    log = {}
    tf = {r["tag"] for r in rows if r["focal"] == 1}
    rows = [r for r in rows if r["tag"] in tf and r["focal"] is not None and r["rec"] not in drop_recs]
    key = lambda r: (r["tag"], r["rec"], r["line"])
    by = {}
    for r in rows:
        by.setdefault((r["tag"], r["rec"]), []).append(r)
    echo = set()
    for rr in by.values():
        W = [r for r in rr if r["focal"] == 1]
        for o in rr:
            if o["focal"] == 0 and any(abs(w["t"] - o["t"]) < ECHO_S and same(w, o) for w in W):
                echo.add(key(o))
    cross = set()
    byd = {}
    for r in rows:
        byd.setdefault(r["date"], []).append(r)
    for rr in byd.values():
        for w in rr:
            if w["focal"] == 1 and any(x["tag"] != w["tag"] and same(w, x) for x in rr):
                cross.add(key(w))
    near = set()
    if ipi_screen:
        for t in tf:
            v = [r["ipi"] for r in rows if r["tag"] == t and r["focal"] == 1 and r["ipi"] is not None]
            if not v:
                continue
            m = float(np.median(v))
            near |= {key(r) for r in rows if r["tag"] == t and r["focal"] == 0
                     and r["ipi"] is not None and abs(r["ipi"] - m) < IPI_NEAR}
    log.update(rows=len(rows), echo=len(echo), cross=len(cross), ipi_near=len(near))
    cl = []
    nw = no = 0
    for (tag, rec), rr in sorted(by.items()):
        rr = sorted((r for r in rr if key(r) not in echo | near | set(drop)), key=lambda r: r["t"])
        if not rr:
            continue
        groups = [[rr[0]]]
        for r in rr[1:]:
            (groups.append([r]) if r["t"] - groups[-1][-1]["t"] > GAP_S else groups[-1].append(r))
        for g in groups:
            W = [r for r in g if r["focal"] == 1 and not (cross_screen and key(r) in cross)]
            O = [r for r in g if r["focal"] == 0]
            nw, no = nw + len(W), no + len(O)
            if W and O:
                cl.append(dict(unit=unit(g[0]), rec=rec, start=g[0]["t"], span=g[-1]["t"] - g[0]["t"] + 1.0,
                               W=np.array([r["t"] for r in W]), O=np.array([r["t"] for r in O]), Wr=W, Or=O))
    log.update(wearer=nw, other=no, bouts=len(cl))
    return cl, log


# --------------------------------------------------------------- counting

def counts(W, O):
    O = np.sort(O)
    out = np.zeros(len(NAMES))
    for i, nm in enumerate(NAMES):
        lo, hi = WIN[nm]
        out[i] = (np.searchsorted(O, W - lo, side="right") - np.searchsorted(O, W - hi, side="right")).sum()
    return out


def score(cl):
    units = sorted({c["unit"] for c in cl})
    ui = {u: i for i, u in enumerate(units)}
    obs = np.zeros((len(units), len(NAMES)))
    rot = np.zeros((N_ROT, len(units), len(NAMES)))
    rng = np.random.default_rng(SEED)
    for c in cl:
        k = ui[c["unit"]]
        obs[k] += counts(c["W"], c["O"])
        u = rng.uniform(0.0, c["span"], size=N_ROT)
        for j in range(N_ROT):
            rot[j, k] += counts(c["W"], c["start"] + np.mod(c["O"] - c["start"] + u[j], c["span"]))
    return units, obs, rot


def jitter(cl, units):
    ui = {u: i for i, u in enumerate(units)}
    sim = np.zeros((N_JIT, len(units), len(NAMES)))
    rng = np.random.default_rng(JIT_SEED)
    for j in range(N_JIT):
        for c in cl:
            sim[j, ui[c["unit"]]] += counts(c["W"], c["O"] + rng.uniform(-JIT, JIT, len(c["O"])))
    return sim


def boot(units, num, den, seed=SEED + 1):
    rng = np.random.default_rng(seed)
    r = []
    for _ in range(N_BOOT):
        idx = rng.integers(0, len(units), len(units))
        if den[idx].sum() > 0:
            r.append(num[idx].sum() / den[idx].sum())
    return np.percentile(r, [2.5, 97.5]) if r else (float("nan"), float("nan"))


def summ(units, obs, null, nm, keep=None):
    i = NAMES.index(nm)
    sel = [k for k, u in enumerate(units) if keep is None or keep(u)]
    O = obs[sel, i].sum()
    tot = null[:, sel, i].sum(axis=1)
    E = tot.mean()
    Ou, Eu = obs[sel, i], null[:, sel, i].mean(axis=0)
    lo, hi = boot([units[k] for k in sel], Ou, Eu)
    return dict(O=O, E=E, OE=O / E if E > 0 else float("nan"), p=(1 + (tot >= O).sum()) / (1 + len(tot)),
                lo=lo, hi=hi, Ou=Ou, Eu=Eu, units=[units[k] for k in sel])


def frozen_verdict(units, obs, rot):
    c0, rp, rm = (summ(units, obs, rot, n) for n in ("C0", "R+", "R-"))
    if c0["E"] < 5:
        return "insufficient (E(C0) < 5)", c0, rp, rm, ""
    el = [(o, e) for o, e in zip(c0["Ou"], c0["Eu"]) if e >= 0.5]
    half = bool(el) and sum(o > e for o, e in el) >= len(el) / 2
    dom = c0["units"][int(np.argmax(c0["Ou"]))]
    nd = summ(units, obs, rot, "C0", keep=lambda u: u != dom)
    note = "eligible units %d, O>E on at least half %s; without %s: %d vs %.2f" % (len(el), half, dom, nd["O"], nd["E"])
    if c0["OE"] >= 1.5 and c0["p"] <= 0.05 and c0["lo"] > 1 and half and nd["E"] > 0 and nd["O"] / nd["E"] > 1:
        return "H_shared supported", c0, rp, rm, note
    if c0["hi"] < 1.25 and (rp["lo"] > 1 or rm["lo"] > 1):
        return "consistent with reaction only", c0, rp, rm, note
    return "inconclusive", c0, rp, rm, note


def line(nm, s):
    return "  %-7s O %4d  E %7.2f  O/E %.3f  p_upper %.3f  unit-bootstrap [%.3f, %.3f]" % (
        nm, s["O"], s["E"], s["OE"], s["p"], s["lo"], s["hi"])


def block(title, rows, unit, show_units=False, h2=False, **kw):
    cl, log = prepare(rows, unit, **kw)
    units, obs, rot = score(cl)
    v, c0, rp, rm, note = frozen_verdict(units, obs, rot)
    print("\n== %s" % title)
    print("  counts: %s, units %d" % (log, len(units)))
    for nm, s in (("C0", c0), ("R+", rp), ("R-", rm)):
        print(line(nm, s))
    for lam in ("@25", "@100"):
        print(line("C0" + lam, summ(units, obs, rot, "C0" + lam)))
    print("  %s" % note)
    print("  FROZEN VERDICT (H1): %s" % v)
    if show_units:
        for u, o, e in zip(c0["units"], c0["Ou"], c0["Eu"]):
            print("    C0 %-22s O %3d  E %6.2f" % (u, o, e))
        print("  25 ms bins:", " ".join("%d/%.1f" % (obs[:, NAMES.index(n)].sum(), rot[:, :, NAMES.index(n)].sum(axis=1).mean())
                                     for n in NAMES if n.startswith("bin")))
    if h2:
        sim = jitter(cl, units)
        j = summ(units, obs, sim, "C0")
        i0, im, ip = NAMES.index("C0"), NAMES.index("F-"), NAMES.index("F+")
        ratio = obs[:, i0].sum() / ((obs[:, im].sum() + obs[:, ip].sum()) / 2) if (obs[:, im].sum() + obs[:, ip].sum()) else float("nan")
        lo, hi = boot(units, obs[:, i0], (obs[:, im] + obs[:, ip]) / 2, seed=SEED + 3)
        print("  jitter +/-%.1f s: C0 O %d E %.2f O/E %.3f p_upper %.3f | flanks %d, %d | centre/flank %.3f [%.3f, %.3f]"
              % (JIT, j["O"], j["E"], j["OE"], j["p"], obs[:, im].sum(), obs[:, ip].sum(), ratio, lo, hi))
        if j["E"] < 5:
            h = "insufficient (E_jitter(C0) < 5)"
        elif j["OE"] >= 1.5 and j["p"] <= 0.05:
            h = "precise coincidence"
        elif hi < 1:
            h = "reaction notch"
        else:
            h = "no specificity"
        print("  H2: %s" % h)
    return cl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s19a")
    ap.add_argument("--s04")
    a = ap.parse_args()
    if a.s19a:
        rows = load_s19a(a.s19a)
        sh = shared_lines(rows)
        print("S19A implementation check: shared-click other rows %d (expect 154)" % len(sh))
        block("S19A frozen (expect C0 52 vs 19.81, R+ 276 vs 181.92, R- 304 vs 192.07, cross 272)",
              rows, lambda r: r["date"])
        block("S19A shared-click screened (study-1 post hoc gave 35 vs 17.87; jitter 35 vs 33.21)",
              rows, lambda r: r["date"], drop=sh, h2=True)
    if a.s04:
        rows = load_s04(a.s04)
        sh = shared_lines(rows)
        print("S04 rows with Focal labels: %d (wearer %d, other %d); shared-click other rows %d"
              % (len(rows), sum(r["focal"] == 1 for r in rows), sum(r["focal"] == 0 for r in rows), len(sh)))
        unit = lambda r: r["rec"]
        cl = block("S04 H1 frozen rule (unit = clip)", rows, unit, show_units=True)
        block("S04 H1 with shared-click screen + H2", rows, unit, show_units=True, drop=sh, h2=True)
        block("S04 sensitivity: without sw140b_Coda_27 (W03 clip), screened", rows, unit, drop=sh,
              drop_recs=("sw140b_Coda_27",), h2=True)
        block("S04 sensitivity: no cross-tag screen", rows, unit, cross_screen=False)
        block("S04 sensitivity: IPI-near others dropped", rows, unit, ipi_screen=True)
        print("\n== S04 C0 pairs (clip, wearer row, other row, lag ms, clicks)")
        for c in cl:
            for w in c["Wr"]:
                for o in c["Or"]:
                    l = w["t"] - o["t"]
                    if -0.05 <= l < 0.05:
                        print("  %s\t%d\t%d\t%.1f\t%d\t%d\tshared=%s" % (c["rec"], w["line"], o["line"], l * 1000,
                                                                     w["n"], o["n"], (o["tag"], o["rec"], o["line"]) in sh))


if __name__ == "__main__":
    main()
