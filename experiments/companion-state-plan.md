# Whose descent goes with a regular coda? · plan

Frozen before any regular-share count by movement state was computed on this branch. Track: independent check of the open [#539](https://github.com/DenisSergeevitch/whales2human/pull/539) claim, beside [W02](../discoveries/dive.md) and [F04](../theories/failed/dive-state.md). Owner: unassigned (local branch `companion-own-state`). Agent: Claude Opus 5.5 in Claude Code.

## Why

#539 reports that other voices recorded on a tag use a *regular* coda (five clicks or more, first four gaps each 20–30% of their sum) far more often while the tag wearer is in steep descent (0.42) than while it is level (0.11). Its own strongest rival is that the companion was descending too. W02 already links a fast opening to the caller's *own* descent, so a companion that dives with the wearer would produce the same table without any response to the wearer. #539's direct check (D2) had 7 calls.

The two explanations make different predictions about a whale whose own movement we can measure while its partner's state varies:

- **Partner effect** (#539 as a listener-side reading). A whale calls regularly more often when *the other* tagged whale is descending, even while the caller itself is level.
- **Own state** (rival). The caller's regular share follows the caller's own state. Once the caller is level, the partner's descent adds nothing.

## Data I have already seen

I read the #539 PR text and plan, including its headline counts (142/338 vs 70/653), its D1 split and its D2 result (2 of 3 regular with the wearer descending and the companion level, 0 of 4 in the opposite cell). I have not run #539's code and will not. Before freezing this plan I inspected the S19A table's columns and per-tag focal counts only. No movement state has been computed on this branch. All recordings below are development dates or already-spent F04 dates (from 1 April 2015), so every result here is **exploratory reanalysis of reused recordings**, not replication.

## Inputs

- [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, as in `inputs.sha256`): `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI9`, `Focal`. Caller assignment = the authors' `Focal` flag on each tag. I use S19A rather than S01 `Whale = 1` because `Focal` explicitly marks the wearer.
- [S06](../SOURCES.md#s06-depth-and-posture) v2 10 Hz `p`, `pitch`, `fs` for the same-day pairs 078a/b/c, 090a/b, 091a/b, 100a/b, 106a/b, 119a/b, 133a/b (133b has no focal codas, so it contributes only as a partner). Hashes checked against `inputs.sha256` or the Mendeley API listing.

## Definitions (copied from #539 where possible)

- **Depth**: trailing median of five samples, as in W02. File time `t` maps to index `floor(10 t)`.
- **State at time t** (5 s window ending at t): **descent** if (depth(t) − depth(t − 5)) / 5 ≥ 0.5 m/s and mean pitch over (t − 5, t] ≤ −20°; **level** if |speed| < 0.3 m/s and |mean pitch| < 20°; otherwise **other**. Pitch is read in radians and converted. Sign check before scoring: the mean pitch must be negative during the steepest 1-minute depth increase of each tag; if not, the sign is flipped for that tag and reported.
- **Regular**: nClicks ≥ 5 and each of ICI1–ICI4 is 20–30% of their sum. Codas with fewer than five clicks are excluded.
- **Wearing window**: a tag's state is used only between its first and last focal coda start (plus the W02 release flags where known), so a released, floating tag cannot be read as "level".

## Clock alignment between same-day tags

TsTo is each tag's own file time. For each same-day tag pair, match codas recorded on both: equal nClicks ≥ 5 and every one of the first min(nClicks − 1, 9) gaps within 3 ms. Take dt = TsTo(A) − TsTo(B) for every match, find the 2 s histogram bin with most matches, and use the median dt within ±1 s of that bin's centre. Require at least 5 matches within that window; otherwise the pair is excluded and reported. Propagation (under ~1 s) is ignored; it is small against a 5 s state window.

## Primary test (P1)

**Unit.** A focal coda on tag B (the caller B is B's wearer). B's state is read from B's own tag at TsTo(B); partner A's state at TsTo(B) + offset from A's tag. Each directed same-day pair counts; with three tags on 078, B's coda is scored against each partner separately and reported per partner, but the pooled P1 uses each B coda once, with its partner chosen as the other tag whose state is defined, preferring the partner with the most matched codas.

**Exclusions.** B's coda is excluded if it matches (same rule as alignment, aligned start within 2 s) a coda that A's tag also flags as focal (a disputed credit), if either state is undefined (outside a wearing window or missing samples), or if it has fewer than five clicks.

**Bouts.** Consecutive focal codas on tag B with start gaps ≤ 60 s form one bout. Bouts are the resampling unit.

**Statistic.** Among B's codas with **B level**:
D = regular share when A is in descent − regular share when A is level, pooled over all codas in those cells.
Uncertainty: 10,000 bootstrap replicates resampling bouts within each date (seed 20261221), 95% percentile interval.

**Decision (frozen).**
- **Insufficient**: the (B level, A descent) cell has fewer than 20 codas, or fewer than 4 bouts, or comes from fewer than 2 dates. Then report counts only.
- **Partner effect supported**: D ≥ 0.20 and the interval's lower end > 0.
- **Partner effect not supported**: the interval's upper end < 0.20.
- Otherwise **inconclusive**.

**Own-state contrast (reported with P1, no threshold).** E = regular share (B descent, A level) − regular share (B level, A level), same bootstrap. If P1 is "not supported" and E ≥ 0.20, the own-state rival is the better account of the regular-share pattern on these pairs.

## Secondary (P2) · Reproduction of the #539 shape with clustered uncertainty

Other-voice codas (`Focal = 0`, ≥ 5 clicks) on tag A within A's wearing window. A's state at the coda start (not at the nearest wearer call, as #539 did; a stated deviation). Difference in regular share, descent − level, pooled, with the same bout-within-date bootstrap (bouts = consecutive other-voice codas on that tag ≤ 60 s apart). This checks whether #539's direction reproduces with the uncertainty computed on bouts rather than individual calls. It cannot separate the two explanations.

## Checks reported regardless of outcome

- Full 2×2 (B state × A state) counts with regular numerators, per date and pooled.
- P1 with the largest-contributing date removed.
- Clock offsets, matched-coda counts and their spread for every pair.
- Every (B level, A descent) coda listed by tag, TsTo and regular flag.

## What this cannot show

Even a supported partner effect would be a co-occurrence, not hearing or a response: A's descent and B's regular calling could share a cause (the group's dive cycle). A clean "not supported" says only that, on these pairs, a level caller did not call more regularly while its tagged partner descended. Tag labels can still misassign callers, and the focal flag is the authors' judgement, not an independent localization.

## Commands (to be filled in with the scorer)

```sh
D="$HOME/whales-data"
python3 -I experiments/companion_state.py --retag "$D/S01/retag.csv" --tags "$D/S06"
```
