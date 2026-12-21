# T01 · Does a whale call before its partner leaves alone?

**Status: inconclusive, because the positive control failed.** On four tag pairs with aligned clocks, the test asked whether whale A's annotated codas cluster in the two minutes before its tagged partner B starts a deep dive alone. The method was first checked on A's own solo departures, and that check found nothing. Across all departures there was **no annotated coda at all** in the window from 120 s before to 30 s after onset. That held for 15 solo partner departures, 13 solo own departures and 10 shared departures. Rotated departure times averaged 0.37 to 0.40 codas per window. The frozen rule therefore returns "no sensitivity", and the window was in the wrong place. A post hoc look shows that, on these tags, annotated codas from every voice start **after** a deep-dive onset, not before it.

Owner: unassigned (local branch `partner-departure-calls`) · Agent: Claude Opus 5.5 in Claude Code · [Frozen plan](../../experiments/partner-departure-plan.md) · [Scorer](../../experiments/partner_departure.py) · [Post hoc diagnostic](../../experiments/partner_departure_diag.py) · [How to repeat](../../experiments/README.md#partner-departure) · Sources [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture) · Parent [T01](dive-intention.md)

## The test

- **Pairs.** 119a/b (29 April 2014), 078a/c (19 March 2015), 090a/b (31 March 2015) and 091a/b (1 April 2015). The clocks are aligned from codas recorded on both tags. Caller roles use the authors' `Focal` flag.
- **Departure.** For each excursion that reaches at least 100 m, the last sample at 10 m or shallower before the 30 m crossing.
- **Solo departure.** An onset at least 120 s from every onset of the other whale, inside the stretch where the caller's codas were annotated.
- **Score.** A's focal codas starting from 120 s before to 30 s after B's solo departure. These were compared with 1,999 rotations of B's departure times within the same stretch.
- **Positive control.** The same score around A's *own* solo departures.

| Departures | Events | Codas per window | Rotation mean | p |
| --- | ---: | ---: | ---: | ---: |
| B leaves alone, A calling | 15 | 0.00 | 0.37 | 1.00 |
| A leaves alone, control | 13 | 0.00 | 0.40 | 1.00 |
| Shared, descriptive | 10 | 0.00 | — | — |

Only three dates contribute eligible events, because the 119a/b annotation stretch contains no eligible onset. The 60 s sensitivity window gives the same zeros. Every event is listed with its locator in the scorer output.

## What went wrong (post hoc)

These checks were written after the frozen result. They explain it and do not rescue it.

- Of 497 focal codas on the eight tags, **0** started in the 120 s before the wearer's own deep-dive onset and **1** in the first 30 s after it. 198 started 30–300 s after onset, during the descent. The rest started before a tag's first deep dive (165) or long after an onset (133).
- Inside the annotated stretches there are 23 deep-dive onsets. Codas from **any voice** on the departing whale's tag in the 120 s before onset: wearer 0, other voices 0. From 30 to 150 s after onset: wearer 93, other voices 75.

**Independent recount.** [`partner_departure_check.py`](../../experiments/partner_departure_check.py) does not import the scorer. It uses raw pressure and a different onset rule: the last sample at 5 m or shallower before the first sample deeper than 50 m. It finds the same 23 onsets inside annotation stretches, with **0** codas of any voice before them and 161 from 30 to 150 s after (168 with the scorer's rule).

This matches the caller-side pattern in [W02](../../discoveries/dive.md) and the observation in [#502](https://github.com/DenisSergeevitch/whales2human/pull/502) that later linked calls were already deep. It also fits the separate companion-state check (local branch `companion-own-state`, not yet submitted), where annotated codas concentrated in shared descents.

## Coverage, not silence

Missing annotation is not silence. The [annotation coverage](annotation-coverage.md) problem applies here with full force. A tag on a whale logging at the surface can be partly out of the water, surface recordings are noisier, and S19A does not document which stretches were annotated exhaustively. These records therefore cannot say whether whales are quiet before a deep dive. They show only that **no annotated call is available in the two minutes before any of these 23 departures**, which is the window a listener-at-surface test of T01 needs.

## Related open work

[#155](https://github.com/DenisSergeevitch/whales2human/pull/155) (@siriusfreak) found any voice in the 2 minutes before only 2 of 78 dives and noted that calls late in surface stays are rarely annotated. [#94](https://github.com/DenisSergeevitch/whales2human/pull/94) (@sliday) found a fast opening in the minute before 1 of 87 departures and in the minute after 16. This study reaches the same coverage gap from the partner's side: B's solo departures with A as the caller, on clock-aligned pairs.

## What this means for T01

- A test of T01 cannot use these annotations to ask whether a call heard at the surface predicts the listener's departure. No call is marked there.
- Every annotated call near a departure comes after the onset, when the caller is already descending. A "forecast" from those calls would include a response already under way, which is the [F02](../failed/descent-command.md) trap.

## Next decisive step

Review the continuous tag audio in the 120 s before each of these 23 onsets, blind to whether the departure was solo or shared, and mark every coda. Also note the sample-level evidence of whether the hydrophone was submerged. If calls are present but unannotated, rerun the frozen plan unchanged on the marked calls. If the audio is clean and calls are absent, record pre-departure silence as a constraint on T01 and on any "announcement" reading of W02.

## Limits

These are reused development and F04 dates on four pairs. Caller roles rest on the authors' flags. Departure onsets come from a single depth rule. No result here bears on hearing, intent or causation.
