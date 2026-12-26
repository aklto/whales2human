"""POST HOC, 26 December 2026, after two comments of @abarsegov on #3260. No rule and no verdict changes.

  1. Which listener each moment of a mixed episode belongs to. An episode joins both directions of a tag pair, so
     "within an episode" is not always "within a listener".
  2. Pooled turns with the compass of sw14_119b repaired (tools/s06.py, both published repairs) instead of dropped.
  3. How many partner codas have any other-voice coda on the listener's tag within 1 s, and whether the two tags
     agree on 1+1+3 against other types. The nearest click count, then the nearest start, picks the counterpart.

  python3 -I experiments/identity_coda_turn_pairs.py RETAG_CSV S06_DIR
"""
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tools")]
import identity_coda_turn as S  # noqa: E402
import identity_coda_turn_review as V  # noqa: E402
import s06  # noqa: E402
import unanswered_turn as U  # noqa: E402

MIRRORED = "sw14_119b"


def mean(v):
    return float(np.mean(v))


def main():
    retag, folder = sys.argv[1], sys.argv[2]
    U.check_hash(retag)
    tags = {t for a, b, _, _ in U.PAIRS for t in (a, b)}
    codas, _ = U.load_codas(retag, {"sw" + t.split("_")[1]: t for t in tags})
    types = S.load_types(retag)
    prh = {t: U.load_prh(folder, t) for t in sorted(tags)}
    offsets = {(a, b): U.estimate_offset(codas[a], codas[b], pub)[0] for a, b, pub, _ in U.PAIRS}
    used = [x for x in V.trace(codas, prh, offsets, types) if x["why"] == "used"]
    first = {a for a, _ in offsets}
    for x in used:
        x["turn"] = U.turn(prh[x["L"]], x["t"], x["t"] + 30)
        x["before"] = U.turn(prh[x["L"]], x["s"] - 30, x["s"])
        x["clock"] = x["t"] if x["L"] in first else x["t"] - x["shift"]  # clock of the pair's first tag
    used.sort(key=lambda x: (x["date"], x["clock"]))
    ep, last = 0, None
    for x in used:
        ep += last is None or x["date"] != last["date"] or x["clock"] - last["clock"] > 120
        x["ep"], last = ep, x
    assert len(used) == 138 and ep == 12

    print("1. EPISODES WITH BOTH CLASSES, BY LISTENER (moments of 1+1+3 / other types)")
    groups = defaultdict(list)
    for x in used:
        groups[x["ep"]].append(x)
    same = 0
    for e, g in groups.items():
        one, oth = [x["turn"] for x in g if x["cue"]], [x["turn"] for x in g if not x["cue"]]
        if not one or not oth:
            continue
        per = {L: (sum(x["cue"] for x in g if x["L"] == L), sum(not x["cue"] for x in g if x["L"] == L)) for L in sorted({x["L"] for x in g})}
        both = [L for L, (p, q) in per.items() if p and q]
        same += bool(both)
        within = "; ".join(f"{L} {mean([x['turn'] for x in g if x['cue'] and x['L'] == L]) - mean([x['turn'] for x in g if not x['cue'] and x['L'] == L]):+.1f} deg" for L in both)
        print(f"  episode {e} ({g[0]['date']}): " + ", ".join(f"{L} {p}/{q}" for L, (p, q) in per.items())
              + f"; episode difference {mean(one) - mean(oth):+.1f} deg; on one listener: {within or 'none'}")
        for L in both:
            h = [x for x in g if x["L"] == L and x["before"] is not None]
            p, q = [x for x in h if x["cue"]], [x for x in h if not x["cue"]]
            if p and q:
                print(f"    {L}, only the {len(p)}/{len(q)} moments with a readable turn before the coda: difference before "
                      f"{mean([x['before'] for x in p]) - mean([x['before'] for x in q]):+.1f} deg, after {mean([x['turn'] for x in p]) - mean([x['turn'] for x in q]):+.1f} deg")
    print(f"  episodes that compare both classes on one listener: {same}")

    print("\n2. POOLED TURN WITH THE COMPASS OF sw14_119b REPAIRED (1+1+3, other)")
    print(f"  as published: {mean([x['turn'] for x in used if x['cue']]):.2f}, {mean([x['turn'] for x in used if not x['cue']]):.2f}")
    for blame in ("acc", "mag"):
        m = s06.loadmat(str(Path(folder) / f"{MIRRORED}prh10.mat"), blame=blame, squeeze_me=True)
        h = dict(prh[MIRRORED], head=np.asarray(m["head"], float), pitch=np.asarray(m["pitch"], float))
        new = [U.turn(h if x["L"] == MIRRORED else prh[x["L"]], x["t"], x["t"] + 30) for x in used]
        assert None not in new
        print(f"  repair by {blame}: {mean([n for n, x in zip(new, used) if x['cue']]):.2f}, {mean([n for n, x in zip(new, used) if not x['cue']]):.2f}; "
              f"turns changed {sum(abs(n - x['turn']) > 1e-6 for n, x in zip(new, used))}")

    print("\n3. THE SAME CODA ON THE LISTENER'S TAG (any other-voice row within 1 s)")
    linked = []
    for x in used:
        c = [d for d in codas[x["L"]] if not d["focal"] and abs(d["start"] - x["s"]) <= 1.0]
        if c:
            d = min(c, key=lambda d: (abs(len(d["ici"]) - len(x["coda"]["ici"])), abs(d["start"] - x["s"])))
            ty, _ = types[("sw" + x["L"].split("_")[1], round(d["start"], 4))]
            linked.append((x, ty))
    agree = [(x, ty) for x, ty in linked if (ty == "1+1+3") == bool(x["cue"])]
    print(f"  linked {len(linked)} of 138; strict 2 ms copies {sum(x['shared'] for x in used)}; same class on both tags {len(agree)}")
    for x, ty in linked:
        if (ty == "1+1+3") != bool(x["cue"]):
            print(f"    differs: episode {x['ep']}, listener {x['L']}, caller's tag {x['type']}, listener's tag {ty}")
    for name, g in (("linked", linked), ("linked with agreeing class", agree)):
        cell = defaultdict(set)
        for x, _ in g:
            cell[(x["ep"], x["L"])].add(x["cue"])
        print(f"  both classes on one listener in one episode, {name}: {sum(len(v) == 2 for v in cell.values())}")


if __name__ == "__main__":
    main()
