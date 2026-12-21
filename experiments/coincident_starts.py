"""Starts too close for either whale to have heard the other.

Plan: experiments/coincident-starts-plan.md (frozen before scoring).

For each tag, lag l = wearer coda onset - other-voice coda onset, both read on
the tag. In |l| < lambda neither start can be a reaction to the other's first
click, whatever their separation. Counts in that window are compared with a
within-cluster rotation of the other-voice onsets.

Usage:
  python3 -I experiments/coincident_starts.py --test
  python3 -I experiments/coincident_starts.py RETAG_CSV [--pairs FILE]
"""

import argparse
import csv
import math
import sys

import numpy as np

SEED = 20261221
N_ROT = 999
N_BOOT = 2000
GAP_S = 30.0            # activity cluster rule
ECHO_WINDOW_S = 1.0     # same-tag echo or duplicate screen
ICI_TOL_S = 0.002       # 2 ms on every gap
IPI_NEAR_MS = 0.1
MAX_LAG = 1.0
HEB_MONTH = {"מרץ": "03", "מאי": "05"}


def windows_for(lam):
    """Return named [lo, hi) windows in seconds for a latency bound lam."""
    return [("C0", -lam, lam), ("R+", lam, MAX_LAG), ("R-", -MAX_LAG, -lam)]


def all_windows():
    w = []
    for lam, tag in ((0.050, ""), (0.025, "@25"), (0.100, "@100")):
        for name, lo, hi in windows_for(lam):
            w.append((name + tag, lo, hi))
    for k in range(24):
        lo = -0.300 + 0.025 * k
        w.append(("bin%+04d" % round(lo * 1000), lo, lo + 0.025))
    return w


WINDOWS = all_windows()
WIN_INDEX = {name: i for i, (name, _, _) in enumerate(WINDOWS)}


# ----------------------------------------------------------------- loading

def parse_date(s):
    parts = s.split("-")
    month = HEB_MONTH.get(parts[1], parts[1])
    return "%s-%s-%s" % (parts[2], month, parts[0])


def load(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rd = csv.DictReader(fh)
        for i, r in enumerate(rd):
            line = i + 2
            foc = r["Focal"].strip()
            n = int(float(r["nClicks"]))
            icis = [float(r["ICI%d" % k] or 0) for k in range(1, 41)][: max(n - 1, 0)]
            ipis = []
            for k in range(1, 41):
                v = r.get("IPI%d" % k, "")
                try:
                    v = float(v)
                except ValueError:
                    continue
                if v > 0 and not math.isnan(v):
                    ipis.append(v)
            rows.append({
                "line": line,
                "tag": r["Tag"],
                "rec": r["REC"],
                "t": float(r["TsTo"]),
                "focal": None if foc == "" else int(float(foc)),
                "n": n,
                "icis": icis,
                "ipi": float(np.median(ipis)) if ipis else None,
                "date": parse_date(r["Date"]),
            })
    return rows


def same_rhythm(a, b):
    if a["n"] != b["n"] or len(a["icis"]) != len(b["icis"]):
        return False
    return all(abs(x - y) <= ICI_TOL_S for x, y in zip(a["icis"], b["icis"]))


# ----------------------------------------------------------------- screens

def prepare(rows, cross_screen=True, ipi_screen=False):
    """Apply the fixed screens. Return per-tag structures and a count log."""
    log = {"rows": len(rows)}
    tags_with_focal = {r["tag"] for r in rows if r["focal"] == 1}
    log["tags_excluded_no_focal"] = sorted({r["tag"] for r in rows} - tags_with_focal)
    rows = [r for r in rows if r["tag"] in tags_with_focal and r["focal"] is not None]
    log["rows_kept_tags"] = len(rows)

    by_rec = {}
    for r in rows:
        by_rec.setdefault((r["tag"], r["rec"]), []).append(r)

    # same-tag echo or duplicate screen
    echo = set()
    for key, rr in by_rec.items():
        wear = [r for r in rr if r["focal"] == 1]
        for o in rr:
            if o["focal"] != 0:
                continue
            for w in wear:
                if abs(w["t"] - o["t"]) < ECHO_WINDOW_S and same_rhythm(w, o):
                    echo.add(o["line"])
                    break
    log["other_removed_echo"] = len(echo)

    # cross-tag duplicate screen on wearer rows
    cross = set()
    by_date = {}
    for r in rows:
        by_date.setdefault(r["date"], []).append(r)
    for d, rr in by_date.items():
        for w in rr:
            if w["focal"] != 1:
                continue
            for x in rr:
                if x["tag"] != w["tag"] and same_rhythm(w, x):
                    cross.add(w["line"])
                    break
    log["wearer_cross_flagged"] = len(cross)

    # IPI-near screen on other rows (sensitivity only)
    ipi_near = set()
    if ipi_screen:
        wmed = {}
        for t in tags_with_focal:
            v = [r["ipi"] for r in rows if r["tag"] == t and r["focal"] == 1 and r["ipi"] is not None]
            wmed[t] = float(np.median(v)) if v else None
        for r in rows:
            if r["focal"] == 0 and r["ipi"] is not None and wmed.get(r["tag"]) is not None:
                if abs(r["ipi"] - wmed[r["tag"]]) < IPI_NEAR_MS:
                    ipi_near.add(r["line"])
    log["other_removed_ipi_near"] = len(ipi_near)

    clusters = []  # (tag, date, rec, W array, W lines, O array, O lines)
    nw = no = 0
    for (tag, rec), rr in sorted(by_rec.items()):
        rr = [r for r in rr if r["line"] not in echo and r["line"] not in ipi_near]
        rr.sort(key=lambda r: r["t"])
        if not rr:
            continue
        groups = [[rr[0]]]
        for r in rr[1:]:
            if r["t"] - groups[-1][-1]["t"] > GAP_S:
                groups.append([r])
            else:
                groups[-1].append(r)
        for g in groups:
            W = [r for r in g if r["focal"] == 1 and not (cross_screen and r["line"] in cross)]
            O = [r for r in g if r["focal"] == 0]
            nw += len(W)
            no += len(O)
            if not W or not O:
                continue
            start = g[0]["t"]
            span = g[-1]["t"] - start + 1.0
            clusters.append({
                "tag": tag, "date": g[0]["date"], "rec": rec,
                "start": start, "span": span,
                "W": np.array([r["t"] for r in W]), "Wr": W,
                "O": np.array([r["t"] for r in O]), "Or": O,
            })
    log["wearer_onsets"] = nw
    log["other_onsets"] = no
    log["clusters_with_both"] = len(clusters)
    return clusters, log


# ----------------------------------------------------------------- counting

def count_pairs(W, O_sorted):
    """Counts of pairs with l = w - o in each window [lo, hi)."""
    out = np.zeros(len(WINDOWS), dtype=np.int64)
    for i, (_, lo, hi) in enumerate(WINDOWS):
        # w - o in [lo, hi)  <=>  o in (w - hi, w - lo]
        a = np.searchsorted(O_sorted, W - hi, side="right")
        b = np.searchsorted(O_sorted, W - lo, side="right")
        out[i] = int((b - a).sum())
    return out


def score(clusters, n_rot=N_ROT, seed=SEED):
    tags = sorted({c["tag"] for c in clusters})
    ti = {t: i for i, t in enumerate(tags)}
    obs = np.zeros((len(tags), len(WINDOWS)), dtype=np.int64)
    rot = np.zeros((n_rot, len(tags), len(WINDOWS)), dtype=np.int64)
    rng = np.random.default_rng(seed)
    for c in clusters:
        k = ti[c["tag"]]
        obs[k] += count_pairs(c["W"], np.sort(c["O"]))
        u = rng.uniform(0.0, c["span"], size=n_rot)
        rel = c["O"] - c["start"]
        for j in range(n_rot):
            Or = np.sort(c["start"] + np.mod(rel + u[j], c["span"]))
            rot[j, k] += count_pairs(c["W"], Or)
    return tags, obs, rot


def pairs_in(clusters, lo, hi):
    out = []
    for c in clusters:
        for w in c["Wr"]:
            for o in c["Or"]:
                l = w["t"] - o["t"]
                if lo <= l < hi:
                    out.append((c["tag"], c["date"], c["rec"], w["line"], o["line"],
                                round(l * 1000, 1), w["n"], o["n"]))
    return out


def summarize(tags, dates_of_tag, obs, rot, name, keep=None, rng_seed=SEED + 1):
    i = WIN_INDEX[name]
    sel = [k for k, t in enumerate(tags) if keep is None or keep(t)]
    O = int(obs[sel, i].sum())
    rt = rot[:, sel, i].sum(axis=1)
    E = float(rt.mean())
    p = (1 + int((rt >= O).sum())) / (1 + len(rt))
    # by date
    dates = sorted({dates_of_tag[tags[k]] for k in sel})
    Od = np.array([sum(obs[k, i] for k in sel if dates_of_tag[tags[k]] == d) for d in dates], float)
    Ed = np.array([sum(rot[:, k, i].mean() for k in sel if dates_of_tag[tags[k]] == d) for d in dates], float)
    rng = np.random.default_rng(rng_seed)
    ratios = []
    for _ in range(N_BOOT):
        idx = rng.integers(0, len(dates), len(dates))
        e = Ed[idx].sum()
        if e > 0:
            ratios.append(Od[idx].sum() / e)
    lo, hi = (np.percentile(ratios, [2.5, 97.5]) if ratios else (float("nan"),) * 2)
    return {"O": O, "E": E, "OE": O / E if E > 0 else float("nan"), "p": p,
            "lo": float(lo), "hi": float(hi), "dates": dates, "Od": Od, "Ed": Ed}


def verdict(tags, dates_of_tag, obs, rot):
    c0 = summarize(tags, dates_of_tag, obs, rot, "C0")
    rp = summarize(tags, dates_of_tag, obs, rot, "R+")
    rm = summarize(tags, dates_of_tag, obs, rot, "R-")
    if c0["E"] < 5:
        return "insufficient", c0, rp, rm, None
    elig = [(o, e) for o, e in zip(c0["Od"], c0["Ed"]) if e >= 0.5]
    half = sum(1 for o, e in elig if o > e) >= len(elig) / 2.0 if elig else False
    dom = c0["dates"][int(np.argmax(c0["Od"]))]
    nodom = summarize(tags, dates_of_tag, obs, rot, "C0", keep=lambda t: dates_of_tag[t] != dom)
    drop_ok = nodom["E"] > 0 and nodom["O"] / nodom["E"] > 1
    if c0["OE"] >= 1.5 and c0["p"] <= 0.05 and c0["lo"] > 1 and half and drop_ok:
        v = "H_shared supported (exploratory)"
    elif c0["hi"] < 1.25 and (rp["lo"] > 1 or rm["lo"] > 1):
        v = "consistent with reaction only"
    else:
        v = "inconclusive"
    return v, c0, rp, rm, (dom, nodom, half, len(elig))


# ----------------------------------------------------------------- report

def run(path, pairs_out=None):
    rows = load(path)
    report = {}
    for label, kw in (("primary", {}),
                      ("no cross-tag screen", {"cross_screen": False}),
                      ("IPI-near others dropped", {"ipi_screen": True})):
        clusters, log = prepare(rows, **kw)
        tags, obs, rot = score(clusters)
        dates_of_tag = {c["tag"]: c["date"] for c in clusters}
        report[label] = (clusters, log, tags, obs, rot, dates_of_tag)

    clusters, log, tags, obs, rot, dot = report["primary"]
    print("== Counts (primary)")
    for k, v in log.items():
        print("  %s: %s" % (k, v))
    print("  tags scored: %d on %d dates" % (len(tags), len(set(dot.values()))))

    v, c0, rp, rm, extra = verdict(tags, dot, obs, rot)
    print("\n== Primary windows (lambda = 50 ms), O vs rotation E")
    for nm, s in (("C0 |l|<50ms", c0), ("R+ [50,1000)ms", rp), ("R- (-1000,-50]ms", rm)):
        print("  %-18s O %5d  E %8.2f  O/E %.3f  p_upper %.3f  date-bootstrap 95%% [%.3f, %.3f]"
              % (nm, s["O"], s["E"], s["OE"], s["p"], s["lo"], s["hi"]))
    if extra:
        dom, nodom, half, nelig = extra
        print("  dates with E(C0)>=0.5: %d, O>E on at least half: %s" % (nelig, half))
        print("  without dominant date %s: O %d E %.2f O/E %.3f"
              % (dom, nodom["O"], nodom["E"], nodom["O"] / nodom["E"] if nodom["E"] else float("nan")))
    print("  VERDICT: %s" % v)

    print("\n== C0 by date")
    for d, o, e in zip(c0["dates"], c0["Od"], c0["Ed"]):
        print("  %s  O %3d  E %6.2f" % (d, o, e))
    print("\n== C0 by tag")
    i = WIN_INDEX["C0"]
    for k, t in enumerate(tags):
        print("  %s  O %3d  E %6.2f" % (t, obs[k, i], rot[:, k, i].mean()))

    print("\n== Descriptive 25 ms bins (l = wearer - other)")
    for name, lo, hi in WINDOWS:
        if name.startswith("bin"):
            j = WIN_INDEX[name]
            O = obs[:, j].sum()
            E = rot[:, :, j].sum(axis=1).mean()
            print("  [%+5d,%+5d) ms  O %4d  E %7.2f  O/E %.2f" % (round(lo * 1000), round(hi * 1000), O, E, O / E if E else float("nan")))

    print("\n== Sensitivities (C0, R+, R-)")
    for lam in ("@25", "@100"):
        parts = []
        for w in ("C0", "R+", "R-"):
            s = summarize(tags, dot, obs, rot, w + lam)
            parts.append("%s O %d E %.2f O/E %.3f p %.3f [%.3f, %.3f]" % (w, s["O"], s["E"], s["OE"], s["p"], s["lo"], s["hi"]))
        print("  lambda %s ms: %s" % (lam[1:], " | ".join(parts)))
    s = summarize(tags, dot, obs, rot, "C0", keep=lambda t: t != "sw061b")
    print("  without sw061b: C0 O %d E %.2f O/E %.3f p %.3f [%.3f, %.3f]" % (s["O"], s["E"], s["OE"], s["p"], s["lo"], s["hi"]))
    for label in ("no cross-tag screen", "IPI-near others dropped"):
        cl, lg, tg, ob, ro, dt = report[label]
        parts = []
        for w in ("C0", "R+", "R-"):
            s = summarize(tg, dt, ob, ro, w)
            parts.append("%s O %d E %.2f O/E %.3f p %.3f [%.3f, %.3f]" % (w, s["O"], s["E"], s["OE"], s["p"], s["lo"], s["hi"]))
        extra_log = ("wearer onsets %d, other onsets %d, IPI-near removed %d"
                     % (lg["wearer_onsets"], lg["other_onsets"], lg["other_removed_ipi_near"]))
        print("  %s (%s): %s" % (label, extra_log, " | ".join(parts)))

    pl = pairs_in(clusters, -0.050, 0.050)
    print("\n== All %d C0 pairs (tag, date, REC, wearer line, other line, l ms, wearer clicks, other clicks)" % len(pl))
    for p in pl:
        print("  " + "\t".join(str(x) for x in p))
    if pairs_out:
        with open(pairs_out, "w", newline="") as fh:
            wr = csv.writer(fh, delimiter="\t")
            wr.writerow(["tag", "date", "rec", "wearer_line", "other_line", "lag_ms", "wearer_clicks", "other_clicks"])
            wr.writerows(pl)


# ----------------------------------------------------------------- self-tests

def _synthetic(kind, rng):
    rows = []
    line = 2
    t = 0.0
    for c in range(40):
        t += 100.0
        W = np.sort(t + rng.uniform(0, 25, 12))
        O = np.sort(t + rng.uniform(0, 25, 12))
        if kind == "react":
            O = np.sort(np.concatenate([O, []]))
            W = np.sort(np.concatenate([W, O + 0.05 + rng.gamma(2.0, 0.1, len(O))]))
        if kind == "shared":
            W = np.sort(np.concatenate([W, O + rng.uniform(-0.02, 0.02, len(O))]))
        for x in W:
            rows.append({"line": line, "tag": "swT", "rec": "r", "t": float(x), "focal": 1, "n": 5,
                         "icis": [0.2, 0.2, 0.2, 0.2], "ipi": 4.0, "date": "2000-01-01"})
            line += 1
        for x in O:
            rows.append({"line": line, "tag": "swT", "rec": "r", "t": float(x), "focal": 0, "n": 4,
                         "icis": [0.3, 0.1, 0.3], "ipi": 3.0, "date": "2000-01-01"})
            line += 1
    return rows


def selftest():
    global N_ROT
    N_ROT_SAVE = N_ROT
    rng = np.random.default_rng(1)
    ok = True

    def oe(rows, name):
        cl, _ = prepare(rows)
        tags, obs, rot = score(cl, n_rot=199)
        dot = {c["tag"]: c["date"] for c in cl}
        return summarize(tags, dot, obs, rot, name)

    s = oe(_synthetic("null", rng), "C0")
    r = oe(_synthetic("null", rng), "R+")
    print("null: C0 O/E %.2f, R+ O/E %.2f" % (s["OE"], r["OE"]))
    ok &= 0.6 < s["OE"] < 1.5 and 0.8 < r["OE"] < 1.25
    rows = _synthetic("react", rng)
    s, r = oe(rows, "C0"), oe(rows, "R+")
    print("planted reaction: C0 O/E %.2f, R+ O/E %.2f" % (s["OE"], r["OE"]))
    ok &= 0.6 < s["OE"] < 1.5 and r["OE"] > 1.5
    s = oe(_synthetic("shared", rng), "C0")
    print("planted coincidence: C0 O/E %.2f" % s["OE"])
    ok &= s["OE"] > 2
    # echo screen
    rows = _synthetic("null", rng)
    w = [x for x in rows if x["focal"] == 1][0]
    dup = dict(w, line=99999, focal=0, t=w["t"] + 0.004)
    cl, log = prepare(rows + [dup])
    print("echo screen removed %d planted duplicate(s)" % log["other_removed_echo"])
    ok &= log["other_removed_echo"] == 1
    # no look at the other tag's clock: cross screen flags only exact rhythm matches
    other = dict(w, line=99998, tag="swU", focal=1, t=5.0)
    cl, log = prepare(rows + [other])
    ok &= log["wearer_cross_flagged"] >= 1
    print("cross-tag screen flagged %d" % log["wearer_cross_flagged"])
    N_ROT = N_ROT_SAVE
    print("SELF-TEST", "PASS" if ok else "FAIL")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("retag", nargs="?")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--pairs")
    a = ap.parse_args()
    if a.test:
        sys.exit(selftest())
    if not a.retag:
        ap.error("RETAG_CSV required")
    run(a.retag, a.pairs)


if __name__ == "__main__":
    main()
