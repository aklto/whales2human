"""POST HOC, 26 December 2026, after @abarsegov's comment on #3272. No verdict depends on it; plan.md and score.py are unchanged.

    python3 -I experiments/cause-logged-listener/who_next.py S19A_CSV S06_DIR

After each of the 160 eligible calls of wearer A: does wearer B start before A's next own coda, or only after it?
The response of the plan (B starts within 10 s of the call's end) mixes the two. Splits it for the strict copy rule.
Uses the loader, matcher and gates of score.py; the order of the next starts is new. Not an independent recount of the gates.
"""
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S  # noqa: E402


def main():
    csv_path, s06dir = sys.argv[1:3]
    S.check_hash(csv_path)
    rows = S.load(csv_path)
    depth = {t: S.depth_series(s06dir, t) for a, b, _, _ in S.PAIRS for t in (a, b)}
    data = []
    for a, b, off, date in S.PAIRS:
        for X, Y, k in ((a, b, off), (b, a, -off)):
            cX, cY = rows[X], rows[Y]
            ownX, ownY = [c for c in cX if c["focal"]], [d for d in cY if d["focal"]]
            othY = [d for d in cY if not d["focal"]]
            startsY = [d["s"] for d in ownY if not any(S.same_call(d, x) and abs(x["s"] - (d["s"] - k)) <= 2 for x in ownX)]
            for c in ownX:
                if not c["ok"]:
                    continue
                s, e = c["s"], c["e"]
                arr, eB = s + k, e + k
                if any(S.same_call(c, d) and abs(d["s"] - arr) <= 2 for d in ownY):
                    continue
                if not (cY[0]["s"] <= arr - 60 and cY[-1]["s"] >= arr + 30 and cX[0]["s"] <= s - 60 and cX[-1]["s"] >= s + 30):
                    continue
                if not (S.covered(depth[X], X, e - 60, e + 30) and S.covered(depth[Y], Y, eB - 60, eB + 30)):
                    continue
                if not (S.at(depth[X], s) >= S.DEPTH_GATE and S.at(depth[Y], arr) >= S.DEPTH_GATE):
                    continue
                strict = any(abs(d["s"] - arr) <= S.COPY_WIN and S.same_call(c, d) for d in othY)
                nb = min((t for t in startsY if t > eB), default=float("inf"))
                na = min((x["s"] + k for x in ownX if x["s"] > s), default=float("inf"))
                hit = nb <= eB + S.HORIZON
                data.append(dict(date=date, strict=strict, any=hit, first=hit and nb < na, after=hit and na <= nb, row=(Y, nb)))
    n = Counter(r["strict"] for r in data)
    assert len(data) == 160 and (n[True], n[False]) == (118, 42)
    print("B starts within 10 s of the end of A's call          strict copy   loose copy only   difference")
    for key, name in (("any", "any order (the plan's response)"), ("first", "B before A's next coda"), ("after", "A again first, then B")):
        v = {q: sum(r[key] for r in data if r["strict"] is q) for q in (True, False)}
        print(f"  {name:50s} {v[True]:3d}/{n[True]}       {v[False]:3d}/{n[False]}          {v[True] / n[True] - v[False] / n[False]:+.4f}")
    hits = [r for r in data if r["any"]]
    print(f"windows with a response {len(hits)}, distinct codas of B among them {len({r['row'] for r in hits})}")
    print("B before A's next coda, by date (strict, loose only, difference)")
    by = defaultdict(list)
    for r in data:
        by[r["date"]].append(r)
    for d, g in sorted(by.items()):
        x, y = [r["first"] for r in g if r["strict"]], [r["first"] for r in g if not r["strict"]]
        print(f"  {d}  {sum(x)}/{len(x)}  {sum(y)}/{len(y)}  {sum(x) / len(x) - sum(y) / len(y):+.3f}")


if __name__ == "__main__":
    main()
