# Plan: holdout of the coincident-starts rule on the May 2018 tags

Status: **frozen before scoring.** Written on 21 December 2026, before computing any lag between wearer and other-voice onsets in these recordings.

## Why

The [coincident-starts](https://github.com/DenisSergeevitch/whales2human/pulls) study (local branch `coincident-starts`, owner @aklto, PR pending) found on S19A (2014–2016) that the tag wearer and another voice start codas within 50 ms of each other 52 times against 19.81 from within-bout rotation (O/E 2.63). Neither start in such a pair can be a reaction to the other's first click. Post hoc, 17 of those pairs involved codas sharing a click with the wearer's coda. The remaining excess matched a ±0.5 s jitter null (35 vs 33.21). This plan applies the frozen rule, unchanged, to recordings that study did not use. It also turns its two post hoc checks into planned tests.

## Data

[S04](../SOURCES.md#s04-may-recordings) first worksheets (Gubnitsky, Mevorach, Gero, Gruber and Diamant, 2025): 27 files listed in [lead-runs/inputs.tsv](lead-runs/inputs.tsv), with SHA-256 checked against [inputs.sha256](inputs.sha256). Columns are `Coda size`, `Focal`, `Intensity`, `IPI [ms]` and click arrival times `ToA [sec]` from column five. **Only the 19 clips with `Focal` labels are used.** sw140b clips 7, 8, 28, 30, 31, 33, 36 and 38 have no labels and are excluded. The clips cover tags sw140a and sw140b on 20 May 2018 (paired, within metres) and sw143a on 23 May 2018. The labelled clips hold 274 wearer rows and 241 other-voice rows by header count. These recordings were not used by the S19A study.

## Frozen rule (unchanged from [the S19A plan](coincident-starts-plan.md) except where noted)

- ℓ = wearer onset (first ToA of a `Focal` = 1 row) − other-voice onset (`Focal` = 0), within one clip (REC = clip).
- Windows: C0 = [−50, 50) ms, R+ = [50, 1000) ms, R− = [−1000, −50) ms. Descriptive 25 ms bins from −300 to +300 ms. λ = 25 and 100 ms sensitivities.
- Same-tag echo screen: drop an other-voice row with the same click count and every gap within 2 ms of a wearer row starting within 1 s.
- Cross-tag screen: drop a wearer row if a row on another tag of the same date has the same click count and every gap within 2 ms.
- Bouts: 30 s gap rule within a clip. Null: circular rotation of other-voice onsets within each bout over (span + 1 s), 999 rotations, seed 20261221.
- **Adapted unit (two dates only).** The bootstrap, the "at least half" rule and the dominant-unit drop use the **clip** in place of the date. The bootstrap resamples clips (2,000 draws). The "half" rule counts clips with E(C0) ≥ 0.5. The drop removes the clip with the most C0 pairs.
- **H1 (frozen verdict):** shared timing supported if O/E(C0) ≥ 1.5, p_upper ≤ 0.05, bootstrap lower bound > 1, O > E on at least half of the eligible clips, and O/E > 1 without the dominant clip. "Consistent with reaction only" if the upper bound is < 1.25 and a flank's lower bound is > 1. **Insufficient if E(C0) < 5.** Otherwise inconclusive.

## Planned tests (were post hoc in the S19A study)

- **Shared-click screen.** Other-voice rows with any click within 1 ms of a click of a wearer row on the same clip are dropped. Report H1 with and without it.
- **H2 specificity**, on the shared-click-screened sample. Each other-voice onset is jittered by U(−0.5, 0.5) s (999 draws, seed 20261228). The centre/flank ratio is O(C0) / mean(O[−150, −50), O[50, 150)), with a clip bootstrap.
  - **Precise coincidence:** O/E_jitter(C0) ≥ 1.5 and p_upper ≤ 0.05.
  - **Reaction notch:** centre/flank ratio upper bound < 1.
  - **No specificity:** neither.
  - **Insufficient:** E_jitter(C0) < 5.
- Expected from S19A: H1 supported, H2 no specificity. **H1 fails** if, with E(C0) ≥ 5, the verdict is inconclusive or reaction only.

## Sensitivities (reported, not decisive)

- Without `sw140b_Coda_27`. [W03](../discoveries/paired-starts.md) used its joint rhythm switches, which are near-coincident starts. This is the one known prior use of these clips for a related claim.
- Without the cross-tag screen. Only sw143a (one tag, 23 May).
- Drop other-voice codas with `IPI [ms]` within 0.1 ms of the tag's median wearer IPI.

## Implementation check before scoring

The holdout scorer is written separately from the S19A scorer. Before it reads S04, it must reproduce the S19A frozen numbers exactly on `retag.csv`: C0 52 vs 19.81, R+ 276 vs 181.92, R− 304 vs 192.07, 272 cross-flagged and 154 shared-click rows. If it does not, it is fixed before any S04 run.

## Data already seen

The header row and `Focal` counts per clip (above). No click times were compared. These clips were used by W03, #404, #493, #516, #738 and others, for other questions. W03's joint switches on `sw140b_Coda_27` are near-coincident starts by construction, hence the sensitivity above.

## Related open PRs

[#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) (overlap excess both ways on S19A), [#738](https://github.com/DenisSergeevitch/whales2human/pull/738) (post-coda shortage holdout on these 19 clips), [#493](https://github.com/DenisSergeevitch/whales2human/pull/493) (onset-join excess transfer to May 2018, inconclusive at 1.40× pooled with 23 May reversed) and [#778](https://github.com/DenisSergeevitch/whales2human/pull/778) (W03 lags). #493 is the closest: it transfers the one-second join excess. This plan tests the reaction-free ±50 ms window and its specificity against local jitter, which #493 does not.
