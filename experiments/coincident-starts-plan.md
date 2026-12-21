# Plan: starts too close for either whale to have heard the other

Status: **frozen before scoring.** Written on 21 December 2026, before computing any count of wearer starts by lag relative to another voice's onset. Exploratory reanalysis of reused recordings.

## Question

[#737](https://github.com/DenisSergeevitch/whales2human/pull/737) found that a tag wearer starts a coda in the second after another voice's first click about 2.5 times as often as its own calling cycle predicts. Much of that excess fell within 0.2 s of the onset's arrival on the tag. The PR left open whether this is a reaction to the heard onset or shared anticipation. [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) reported the mirror excess (other voices starting into the wearer's codas).

The following arithmetic separates the two without knowing where the other whale is. The tag sits on the wearer, so the arrival of a sound on the tag is the arrival at the wearer. Let ℓ = (wearer start on the tag) − (other voice's first click on the tag). Let τ ≥ 0 be the unknown travel time between the whales and λ the shortest reaction latency.

- If the **wearer reacted** to the other's first click, ℓ ≥ λ.
- If the **other voice reacted** to the wearer's first click, it emitted at least τ + λ after the wearer did. Its click reached the tag at least 2τ + λ after the wearer's start, so ℓ ≤ −2τ − λ ≤ −λ.
- So in the window **|ℓ| < λ, neither start can be a reaction to the other's first click**, whatever the distance between them.

An excess of starts inside that window, relative to a null preserving both voices' own rhythms, is direct evidence of coordination that a reaction to the onset cannot explain. Examples would be timing from an earlier shared reference, a shared rhythm or a common external trigger. If all the overlap excess is reactive, the centre window should show no excess while the flanks do.

## Choices

| Item | Choice |
| --- | --- |
| Acoustic distinction | Another voice's coda onset (first click) at a given lag from the wearer's coda onset |
| Caller and recipient | Wearer = `Focal` = 1 coda on that tag. Other voice = `Focal` = 0 coda on the same tag. Other voices are not identified individuals |
| Prediction time | The onsets themselves. No forecast. This is a constraint test on the timing of pairs |
| Behavior | The wearer starting a coda |
| Unit | A (wearer onset, other onset) pair on one tag with \|ℓ\| < 1 s. Each pair is counted once. Dates are the grouping unit for uncertainty |
| Primary window | C0: \|ℓ\| < 50 ms. λ = 50 ms is far below the 175–213 ms mean tone-response times of the fastest trained dolphin in [S81D](../SOURCES.md#s81d-dolphin-response-time). That gives no sperm whale threshold, so 25 ms and 100 ms are reported as sensitivities |
| Flanks | R+ = [50, 1000) ms (wearer could react). R− = (−1000, −50] ms (other could react) |
| Null | Within each activity cluster (onsets of all voices on that tag merged, 30 s gap rule), rotate the other-voice onset train circularly by a uniform random offset over the cluster span. Wearer onsets stay fixed. 999 rotations, seed 20261221. E = mean pair count per window over rotations |
| Expected direction | Shared timing (H_shared): O/E in C0 > 1, comparable to the flanks. Reaction only (H_react): O/E in C0 ≈ 1 with O/E in R+ or R− > 1 |
| Strongest competing explanation | Annotation artefacts that put two labels on one sound: an echo or a duplicate track of the wearer's own coda labelled as another voice. These would sit at ℓ ≈ 0. Next is masking: an other-voice onset within a few ms of a wearer onset may go unmarked, which pushes C0 down |

## Eligibility and screens (fixed)

- Input: [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table `retag.csv` (SHA-256 `17b37605…9856`, as in [inputs.sha256](inputs.sha256)). Columns `Tag`, `REC`, `TsTo`, `nClicks`, `ICI1`–`ICI40`, `Focal`, `Date`, `IPI1`–`IPI40`.
- Time = `TsTo` (seconds on the tag's file clock). Rows are grouped by (`Tag`, `REC`). Pairs and clusters never cross a `REC`.
- Tags with no `Focal` = 1 row (sw133b) are excluded. Rows with missing `Focal` are dropped.
- **Same-tag echo or duplicate screen.** An other-voice row is removed (from observed and rotated trains) if a wearer row on the same `REC` starts within 1 s of it and has the same `nClicks` with every ICI within 2 ms.
- **Cross-tag duplicate screen** (as in #737): a wearer row is removed from the wearer set if another tag on the same date has a row with equal `nClicks` and every ICI within 2 ms, at any time (tag clocks are not aligned). Reported both ways. The primary analysis applies it.
- Date = recording date from `Date` (day and year). Tags sharing a date share a group.

## Score and decision

- O(C0), E(C0) and O/E. Rotation p_upper = (1 + #{rotations with count ≥ O}) / 1000.
- Uncertainty: 2,000 bootstrap draws over dates (resample dates with replacement, sum O and E), 95% percentile interval for O/E.
- **H_shared supported (as exploratory)** if all hold: O/E(C0) ≥ 1.5, p_upper ≤ 0.05, bootstrap lower bound > 1, O > E on at least half of dates with E(C0) ≥ 0.5, and O/E(C0) > 1 after dropping the date with the most C0 pairs.
- **Consistent with reaction only** if the bootstrap upper bound of O/E(C0) is below 1.25 and O/E(R+) or O/E(R−) has a lower bound above 1.
- **Insufficient** if E(C0) < 5. Otherwise **inconclusive**.
- A C0 excess does not show *what* the shared reference is. A C0 deficit with flank excess would not prove the wearer heard anything. It would only be compatible with reaction.

## Reported in all cases

- Counts at each level: rows, removed by each screen, wearer onsets, other onsets, pairs per window, per tag and per date.
- Descriptive 25 ms bins from −300 to +300 ms (O, E).
- Sensitivities: λ = 25 and 100 ms; no cross-tag screen; drop other-voice codas whose median IPI lies within 0.1 ms of the wearer's median IPI on that tag (the #548 concern that they are the wearer's own); without sw061b.
- Every C0 pair listed (tag, REC, both row numbers, ℓ, both click counts) so the pairs can be checked by ear.

## Self-tests before the data run

Synthetic trains: (1) independent Poisson trains give O/E ≈ 1 in every window; (2) planted wearer reactions at ℓ = λ + Gamma give O/E(C0) ≈ 1 and O/E(R+) > 1; (3) planted near-coincident pairs give O/E(C0) > 1; (4) the echo screen removes a planted duplicate.

## Data already seen

All S19A tags were used in my earlier local studies (`companion-own-state`, `partner-departure-calls`), which counted codas by movement state and around dives, not lags between voices. I have read #737's onset-age table (O/E 2.13 at 0–0.2 s after arrival), #548's summary and #319 (interior clicks within 10 ms in 27 of 282 overlaps against 28.17 expected). I have not computed any lag count on these data. All dates are development or already spent F04 dates, so the result is exploratory and cannot be a held-out confirmation.

## Related open PRs (searched for overlap, coincident, simultaneous, latency, anticipation, join, two-tag)

- [#737](https://github.com/DenisSergeevitch/whales2human/pull/737) (@Takexito): wearer joins just-begun codas, positive lags only. This plan adds ℓ < 0 and the reaction-free centre window.
- [#548](https://github.com/DenisSergeevitch/whales2human/pull/548) (@Takexito): the mirror excess at 1 s resolution.
- [#762](https://github.com/DenisSergeevitch/whales2human/pull/762) (@weals-theater): audits whether #737's one-second entries have a cue credited on the other tag. That is a crediting audit, not a lag-window test.
- [#319](https://github.com/DenisSergeevitch/whales2human/pull/319) (@eugeneasib): interior clicks within 10 ms during overlaps. It concerns clicks inside overlapping codas, not onsets.
- [#104](https://github.com/DenisSergeevitch/whales2human/pull/104) (@vdor), [#457](https://github.com/DenisSergeevitch/whales2human/pull/457) (@Takexito): overlap excess and shared clicks.
- [#778](https://github.com/DenisSergeevitch/whales2human/pull/778) (@aklto, W03 lag check) and [W03](../discoveries/paired-starts.md): the same "too early to have heard" logic for joint rhythm switches, on S01 and S04, not on all tag overlaps.
