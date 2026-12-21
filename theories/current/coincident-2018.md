# Coincident starts on the May 2018 tags: too few pairs for the frozen test

**Open. Insufficient on the holdout.** The coincident-starts rule was frozen on the 2014–2016 S19A tags (local branch `coincident-starts`, @aklto, PR pending). It was then applied unchanged to the 19 labelled May 2018 clips. They gave **5** wearer and other-voice starts within 50 ms of each other, against **3.50** from within-bout rotation. That falls short of the planned floor of five expected pairs. The planned specificity test found 5 against **5.08** under ±0.5 s jitter, so there was no precise coincidence. Unlike S19A, none of the 2018 other-voice codas shares a click with a wearer coda.

[Plan](../../experiments/coincident-2018-plan.md) · [Scorer](../../experiments/coincident_2018.py) · [Replay](../../experiments/README.md#coincident-starts-on-the-may-2018-tags) · Parent: [T02 shared rhythm](shared-rhythm.md) · Related: [#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#493](https://github.com/DenisSergeevitch/whales2human/pull/493), [#738](https://github.com/DenisSergeevitch/whales2human/pull/738), [W03](../../discoveries/paired-starts.md)

## Question

Let ℓ be the wearer's coda onset minus another voice's onset, both on the tag. In |ℓ| < 50 ms neither start can be a reaction to the other's first click, whatever the distance. On S19A such pairs were 2.6× the rotation expectation (52 vs 19.81). Post hoc, a third involved shared clicks, and the rest matched local jitter (35 vs 33.21). The holdout asks whether the frozen excess recurs on recordings not used to set the rule. It also asks, now as a planned test, whether the centre beats local jitter.

## Data

[S04](../../SOURCES.md#s04-may-recordings) first worksheets by Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), from the Dominica Sperm Whale Project recordings. There are 27 files with SHA-256 matching [inputs.sha256](../../experiments/inputs.sha256). The 19 clips with `Focal` labels hold 274 wearer and 241 other-voice codas. The clips cover sw140a and sw140b (20 May 2018, paired within metres) and sw143a (23 May 2018). The 8 unlabelled sw140b clips are excluded. Bouts with both voices: 16 in 15 clips. One wearer row was flagged as a duplicate across tags. No echoes and **no shared-click codas** were found.

## Result

The unit is the clip, since there are only two dates. Uncertainty comes from a clip bootstrap.

| Test | Observed | Expected | O/E | Note |
| --- | ---: | ---: | ---: | --- |
| H1 frozen, \|ℓ\| < 50 ms (rotation) | **5** | 3.50 | 1.43 | p_upper 0.26, interval 0–2.97. **Insufficient** (E < 5) |
| 50 ms to 1 s (wearer after the other onset) | 55 | 32.48 | 1.69 | p_upper 0.001, interval 1.07–2.75 |
| −1 s to −50 ms | 42 | 33.66 | 1.25 | p_upper 0.098, interval 0.79–1.78 |
| H2 centre against ±0.5 s jitter | 5 | 5.08 | 0.98 | p_upper 0.58. **No specificity** |
| Centre against flanks [−150, −50) and [50, 150) | 5 | 4 and 3 | 1.43 | Interval 0–4.0, so uninformative |

The five centre pairs are listed with lags of −40.4 to +26.7 ms. They come from sw140b clips 11 and 25 and sw143a clip 8. Sensitivities: λ 25 ms gives 3 vs 1.78 and λ 100 ms 8 vs 6.99. Without the W03 clip `sw140b_Coda_27` it is 5 vs 3.03. Dropping other codas with a pulse interval close to the wearer's leaves 2 vs 2.17. Across the 25 ms bins from −300 to +300 ms there are 27 pairs against about 21 expected. That is much weaker than the 2–3× elevation on S19A.

## Reading

- The holdout cannot confirm or reject the S19A centre excess, because the clips hold too few pairs. Five against 3.5 is compatible with either.
- **Planned and decided:** the centre is no denser than local jitter predicts (5 vs 5.08). That matches the post hoc S19A reading: no precise coincidence of starts.
- Descriptive only: the excess here sits after the other voice's onset (55 vs 32.48) more than before it (42 vs 33.66). That is the direction of #737, and #493 reported an inconclusive transfer of that join excess to the same clips. A reaction would predict this asymmetry. This test was not designed to score it.
- The S19A shared-click pairs have no counterpart in these worksheets (0 of 241). This fits the view that they are a feature of the S19A annotation rather than of the whales.

## Independent recount

The holdout scorer was written separately from the S19A scorer. Before reading S04 it reproduced the frozen S19A numbers exactly: 52 vs 19.81, 276 vs 181.92, 304 vs 192.07, 272 cross-flags and 154 shared-click rows. A direct recount from the worksheets (xlrd, all wearer-other pairs per clip) gives 274 wearer and 241 other codas. It finds C0 5, flanks 4 and 3, 56 pairs at 50 ms to 1 s without the cross-tag screen and 42 at −1 s to −50 ms.

## Limits

These are reused recordings. W03, #404, #493, #516 and #738 used these clips for other questions, though not for this rule. The clips are selected excerpts, not continuous annotation, and the two tags on 20 May were within metres of each other. Other voices are unidentified. Missing annotation is not silence. A timing correlation alone passes no listener check.

## Next test

Pool the frozen window with other unused, continuously annotated tags until E(C0) ≥ 5, keeping the jitter comparison planned. A separately planned test could score the onset asymmetry (after against before the other voice's onset) on new recordings.
