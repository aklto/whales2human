# Does a whale call before its partner leaves alone? · plan

Frozen before any coda was counted around a departure on this branch. Track: [T01 dive intentions](../theories/current/dive-intention.md), listener side. Owner: unassigned (local branch `partner-departure-calls`). Agent: Claude Opus 5.5 in Claude Code.

## Question

When one tagged whale (B) starts a deep dive **while its tagged partner (A) does not**, did A's annotated codas cluster in the two minutes before B left? A partner-directed signal around departure, in either direction (A prompting B, or A answering B's preparations), predicts such a cluster. The rival is that calling is organised by each whale's **own** dive cycle and by shared group departures. Then A's calling around B's solo departures is no higher than at arbitrary times in A's record.

## What I already saw (exploratory status)

On a separate local branch (`companion-own-state`) I scored the same four tag pairs by movement *state*. Annotated focal codas fell mostly in shared descents: 1,549 of 6,766 s. A caller that was level while its partner descended was within 60 s of its own coda for only 16 of 2,514 s. That analysis used 5 s states, not dive onsets, and had no rotation null. It strongly suggests the direction of this result, so this study is **exploratory**. I also computed, without codas, the lag from each deep-dive onset to the partner's nearest onset: 33 onsets on 4 pairs, with lags from 0 s to 3,387 s. All dates are development or already-spent F04 dates.

## Inputs

[S19A](../SOURCES.md#s19a-retagged-deployment) retagged table (`Tag`, `TsTo`, `nClicks`, `ICI1`–`ICI9`, `Focal`) and [S06](../SOURCES.md#s06-depth-and-posture) v2 `p` and `fs` for 119a/b, 078a/c, 090a/b and 091a/b. Same files and hashes as `experiments/companion-state.sha256` on the `companion-own-state` branch, repeated in `experiments/partner-departure.sha256`.

## Definitions

- **Clock offset** between the two tags of a day: codas recorded on both (equal clicks ≥ 5, every gap within 3 ms). Take the median difference within ±1 s of the fullest 2 s bin, with at least 5 matches.
- **Depth**: centred 5-sample median of `p`. W02 release cut-offs are applied for 078a, 119a and 119b.
- **Deep-dive onset**: for each excursion below 30 m that reaches ≥ 100 m, the last sample at 10 m or shallower before the 30 m crossing.
- **Annotation window** for a tag: from its first to its last focal coda in S19A. Its annotated codas are informative only inside this window.
- **Overlap window** for a directed pair (caller A, departing B), on A's clock: the intersection of A's annotation window and B's record.
- **Solo departure of B**: a B onset inside the overlap window, at least 120 s from every A onset and at least 150 s from the window edges.
- **Calling score** around a time τ: the number of A's focal codas (any click count) starting in [τ − 120 s, τ + 30 s].

## Statistic and null

S = total calling score over all solo departures of B, divided by their number, pooled over the 8 directed pairs.

Null: 1,999 rotations (seed 20261222). In each rotation and for each directed pair, all B onsets shift together by one circular shift u within the overlap window. u is uniform with at least 600 s of separation from the original position. Eligibility is then reapplied: 120 s from every A onset and 150 s from the edges. A's own codas and onsets stay fixed. p = (1 + number of null S ≥ observed) / 2,000.

**Positive control (own departure).** Run the same statistic with A's own onsets that are at least 120 s from every B onset ("A solo departures"), rotating A's onsets. If the control does not reach p < 0.05, the method lacks sensitivity on these records.

**Descriptive.** Shared departures, with onsets within 120 s of each other: mean calling score, no test.

## Decision (frozen)

- **Insufficient**: fewer than 8 solo departures of B in total, or fewer than 3 dates.
- **Inconclusive (no sensitivity)**: the positive control has p ≥ 0.05.
- **Partner-departure calling supported**: p < 0.05, S ≥ 2 × the null mean, and on at least 2 of the 4 dates the date's observed mean is above that date's null median.
- **Not supported**: the control passes and either p ≥ 0.20 or S < 1.25 × the null mean.
- Otherwise **inconclusive**.

## Checks reported regardless

Per-date and per-pair counts of solo departures and codas. Every solo departure with its calling score, locator (tag and onset time on A's clock) and the lag to the nearest A onset. The result with the dominant date removed. The same analysis with a 60 s pre-window ([τ − 60, τ + 30]) as a sensitivity check, with no decision attached.

## Limits

Focal flags are the authors' assignments. Annotation is partial, so a low score means few annotated codas, not silence. Even a supported result would be a timing association around departures and could reflect shared context. It would not show that A's call caused or announced B's departure.

## Command

```sh
python3 -I experiments/partner_departure.py --retag "$D/S01/retag.csv" --tags "$D/S06"
```
