"""Post hoc checks for the coincident-starts test (added after the frozen run).

These are not part of the frozen plan. They try to break the result:
  P1  shared-click screen: drop other-voice codas that share any click
      (within 1 ms) with a wearer coda on the same recording, then rerun the
      frozen rotation windows.
  P2  local jitter null: move each other-voice onset by U(-J, J) s
      (J = 0.5 and 1.0), preserving co-activity at the scale of seconds.
  P3  centre versus flanks: O(|l|<50 ms) against the mean of
      [-150,-50) and [50,150) ms. Reactions with latency >= 50 ms by either
      whale would leave a notch (ratio < 1); a smooth non-reactive peak gives
      about 1; precise coincidence gives > 1.

Usage: python3 -I experiments/coincident_starts_posthoc.py RETAG_CSV
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coincident_starts as cs  # noqa: E402

SHARED_TOL = 0.001


def clicks(r):
    return r["t"] + np.concatenate([[0.0], np.cumsum(r["icis"])])


def shared_click_lines(rows):
    by_rec = {}
    for r in rows:
        if r["focal"] is not None:
            by_rec.setdefault((r["tag"], r["rec"]), []).append(r)
    out = set()
    pairs = 0
    for rr in by_rec.values():
        wear = [(r, clicks(r)) for r in rr if r["focal"] == 1]
        for o in rr:
            if o["focal"] != 0:
                continue
            co = clicks(o)
            for w, cw in wear:
                if cw[-1] + 0.01 < co[0] or co[-1] + 0.01 < cw[0]:
                    continue
                if np.min(np.abs(cw[:, None] - co[None, :])) <= SHARED_TOL:
                    out.add(o["line"])
                    pairs += 1
                    break
    return out, pairs


def lag_counts(clusters, edges, jitter=None, rng=None):
    """Counts of l = w - o in [edges[i], edges[i+1]) over all clusters."""
    tot = np.zeros(len(edges) - 1)
    by_date = {}
    for c in clusters:
        O = c["O"]
        if jitter is not None:
            O = O + rng.uniform(-jitter, jitter, len(O))
        O = np.sort(O)
        cnt = np.zeros(len(edges) - 1)
        for i in range(len(edges) - 1):
            a = np.searchsorted(O, c["W"] - edges[i + 1], side="right")
            b = np.searchsorted(O, c["W"] - edges[i], side="right")
            cnt[i] = (b - a).sum()
        tot += cnt
        by_date.setdefault(c["date"], np.zeros(len(edges) - 1))
        by_date[c["date"]] += cnt
    return tot, by_date


EDGES = np.array([-0.150, -0.050, 0.050, 0.150])  # flank-, C0, flank+


def centre_ratio(v):
    return v[1] / ((v[0] + v[2]) / 2.0) if (v[0] + v[2]) > 0 else float("nan")


def report_block(label, clusters, n_draw=999, seed=cs.SEED + 7):
    obs, obs_d = lag_counts(clusters, EDGES)
    print("\n== %s" % label)
    print("  observed: flank- %d  C0 %d  flank+ %d  centre/flank ratio %.3f"
          % (obs[0], obs[1], obs[2], centre_ratio(obs)))
    dates = sorted(obs_d)
    rng = np.random.default_rng(seed)
    boot = []
    for _ in range(cs.N_BOOT):
        idx = rng.integers(0, len(dates), len(dates))
        v = sum(obs_d[dates[i]] for i in idx)
        boot.append(centre_ratio(v))
    boot = np.array([b for b in boot if np.isfinite(b)])
    print("  centre/flank date-bootstrap 95%% [%.3f, %.3f]" % tuple(np.percentile(boot, [2.5, 97.5])))
    for J in (0.5, 1.0):
        rng = np.random.default_rng(seed + int(J * 10))
        sims = np.array([lag_counts(clusters, EDGES, jitter=J, rng=rng)[0] for _ in range(n_draw)])
        E = sims.mean(axis=0)
        p_c0 = (1 + (sims[:, 1] >= obs[1]).sum()) / (1 + n_draw)
        ratios = np.array([centre_ratio(s) for s in sims])
        p_ratio = (1 + (ratios >= centre_ratio(obs)).sum()) / (1 + n_draw)
        print("  jitter +/-%.1f s: E flank- %.2f C0 %.2f flank+ %.2f | C0 O/E %.3f p_upper %.3f | null ratio mean %.3f, p_upper(ratio) %.3f"
              % (J, E[0], E[1], E[2], obs[1] / E[1], p_c0, np.nanmean(ratios), p_ratio))


def main():
    path = sys.argv[1]
    rows = cs.load(path)

    clusters, log = cs.prepare(rows)
    report_block("Primary sample (frozen screens)", clusters)

    shared, npairs = shared_click_lines(rows)
    print("\n== P1 shared-click screen: %d other-voice rows share a click (<= 1 ms) with a wearer coda (%d first matches)"
          % (len(shared), npairs))
    kept = [r for r in rows if r["line"] not in shared]
    cl2, log2 = cs.prepare(kept)
    tags, obs, rot = cs.score(cl2)
    dot = {c["tag"]: c["date"] for c in cl2}
    for w in ("C0", "R+", "R-"):
        s = cs.summarize(tags, dot, obs, rot, w)
        print("  rotation %s: O %d E %.2f O/E %.3f p %.3f [%.3f, %.3f]" % (w, s["O"], s["E"], s["OE"], s["p"], s["lo"], s["hi"]))
    v = cs.verdict(tags, dot, obs, rot)[0]
    print("  frozen rule on screened sample: %s" % v)
    report_block("P1 sample, centre vs flanks and jitter", cl2)

    zero = cs.pairs_in(clusters, -0.0005, 0.0005)
    print("\n== Pairs with |l| < 0.5 ms (possible shared first click)")
    for p in zero:
        print("  " + "\t".join(str(x) for x in p) + "\tshared-click-flag=%s" % (p[4] in shared))


if __name__ == "__main__":
    main()
