# Starts too close for either whale to have heard the other

**Open. Supported as frozen on reused recordings, then weakened by post hoc checks.** On 20 sperm whale tags, the tag wearer and another voice began codas within 50 ms of each other in **52** pairs, against **19.8** expected from rotating the other voices within each calling bout. Neither start in such a pair can be a reaction to the other's first click. However, 17 of the 52 pairs involve codas that share a click with the wearer's coda. The remaining excess is no larger than the density of starts across the surrounding half second. The data show that both voices start in the same sub-second windows. They show no precise coincidence and no clear gap where a reaction would leave one.

[Plan](../../experiments/coincident-starts-plan.md) · [Scorer](../../experiments/coincident_starts.py) · [Post hoc checks](../../experiments/coincident_starts_posthoc.py) · [Independent recount](../../experiments/coincident_starts_check.py) · [Replay](../../experiments/README.md#coincident-starts) · Parent: [T02 shared rhythm](shared-rhythm.md) · Related: [#737](https://github.com/DenisSergeevitch/whales2human/pull/737), [#548](https://github.com/DenisSergeevitch/whales2human/pull/548), [#762](https://github.com/DenisSergeevitch/whales2human/pull/762), [W03](../../discoveries/paired-starts.md)

## Why this window

[#737](https://github.com/DenisSergeevitch/whales2human/pull/737) found that the tag wearer starts a coda in the second after another voice's coda begins about 2.5 times as often as its own rhythm predicts. Much of that excess arrived within 0.2 s, which leaves open whether the wearer reacts to the heard onset or both whales anticipate a shared moment.

The tag sits on the wearer, so arrival on the tag is arrival at the wearer. Let ℓ be the wearer's start minus the other voice's first click, both on the tag. Let λ be the shortest reaction time.

- A wearer reacting to the other's first click needs ℓ ≥ λ.
- The other voice reacting to the wearer's first click hears it τ later, where τ is the travel time between them. It then emits at least λ after that, and its click takes τ more to reach the tag. That gives ℓ ≤ −2τ − λ.
- So **in |ℓ| < λ neither start can be a reaction to the other's first click, whatever the distance.**

We used λ = 50 ms, with 25 and 100 ms as sensitivities. For scale, the fastest of three trained dolphins took 175–213 ms on average to respond to a tone in a [different task](../../SOURCES.md#s81d-dolphin-response-time). That gives no threshold for sperm whales.

## Data

[S19A](../../SOURCES.md#s19a-retagged-deployment) retagged Dominica table (Assayag, Gero, Paradise and Diamant, 2026), recorded by the Dominica Sperm Whale Project. The wearer is `Focal` = 1 and other voices are `Focal` = 0 on the same tag. The other voices are not identified individuals. There are 3,933 rows. sw133b has no wearer marks and was excluded. The screen for duplicates across tags removed 272 wearer rows, and the screen for same-tag echoes removed none. That leaves 1,151 wearer and 2,353 other onsets in 104 bouts with both kinds, on 20 tags and 14 dates (2014–2016). All are development or already spent dates, so the result is **exploratory**.

## Frozen result

The null rotates other-voice onsets circularly within each bout, defined by a 30 s gap rule (999 rotations). The interval is a date bootstrap.

| Window (ℓ) | Observed | Rotation expectation | O/E | 95% interval |
| --- | ---: | ---: | ---: | --- |
| \|ℓ\| < 50 ms (no reaction possible) | **52** | 19.81 | **2.63** | 2.09–4.34 |
| 50 ms to 1 s (wearer could react) | 276 | 181.92 | 1.52 | 1.31–1.65 |
| −1 s to −50 ms (other could react) | 304 | 192.07 | 1.58 | 1.36–1.98 |

Rotation p_upper = 0.001 for all three windows. O > E on all 8 dates with E ≥ 0.5. Without the dominant date (2 March 2015, 18 pairs), O/E is 3.19. **Frozen verdict: shared timing supported (exploratory).** The result holds at λ = 25 ms (30 vs 9.90) and λ = 100 ms (107 vs 39.64). It also holds without the cross-tag screen (58 vs 22.58) and after dropping other-voice codas with a pulse interval close to the wearer's (36 vs 13.61).

The 25 ms bins are elevated about 2–3.5× from −300 to +300 ms with no step at zero. Examples are [−100, −75) 18 vs 5.11, [−25, 0) 12 vs 5.05 and [0, 25) 18 vs 4.85.

## Trying to break it (post hoc)

These checks were added after seeing the frozen result.

| Check | Result |
| --- | --- |
| **Shared clicks.** 154 other-voice codas share at least one click (within 1 ms) with a wearer coda. All five pairs with \|ℓ\| < 0.5 ms are among them | Removing them leaves **35 vs 17.87** (O/E 1.96, 1.47–3.29). The frozen rule still passes |
| **Local jitter.** Each other-voice onset is moved by U(−0.5, 0.5) s, which keeps co-activity at the scale of seconds | Primary: 52 vs 42.16 (1.23, p 0.064). After the shared-click screen: **35 vs 33.21 (1.05, p 0.40)**. With ±1 s: 52 vs 31.26 (1.66) and 35 vs 25.38 (1.38, p 0.03) |
| **Centre against flanks.** Pairs in \|ℓ\| < 50 ms against the mean of [−150, −50) and [50, 150) ms | Primary: 52 against 58 and 51, ratio 0.95 (0.79–1.33). After the shared-click screen: 35 against 50 and 38, **ratio 0.80 (0.55–1.13)**. The jitter null gives a ratio of 1.01–1.03 |

The window where no reaction is possible holds as many starts per 50 ms as the windows on either side, within wide uncertainty. If the whole excess in the flanks were reactions with latency of at least 50 ms, the centre would sit near the rotation level of about 18. It does not (35). At least the centre excess, and by continuity probably much of the excess under 0.2 s reported in #737, is not a reaction to the heard onset. The ratio of 0.80 still allows reactions to supply up to roughly a third of the flank excess, and its interval includes 1.

## Independent recount

`coincident_starts_check.py` was written separately with pandas, brute-force pair differences, its own screens and a different rotation seed. It reproduces 272 cross-flagged wearer rows, 0 echoes and 154 shared-click codas. It gives C0 52 vs 19.67 (frozen 19.81) and flanks 58 and 51. After the shared-click screen it gives 35 vs 17.45 with flanks 50 and 38. This checks the calculation on the same data, not the biology.

## What this cannot exclude

- **Annotation.** Annotators may mark another voice's onset more completely when it falls near a wearer coda, or split one train between tracks. The shared-click pairs show that this happens. Masking would remove pairs from the centre, which works against an excess.
- **Who coordinates.** Other voices are unidentified tracks on the wearer's tag. A coincidence can involve any member of the group, and missing annotation is not silence.
- **What the shared reference is.** Starting in the same sub-second window could follow a common earlier event (the end of a previous coda, another whale's call) or a shared rhythm. This test does not identify it. It only rules out a reaction to each other's first click for the centre pairs.
- **Reused data.** These are the same DSWP recordings as #104, #465, #548 and #737, so this is not an independent replication.

## Next test

Freeze this window and the jitter comparison, then score them on recordings not yet used, with audio-checked other-voice onsets and the shared-click screen applied before scoring. A clear notch at |ℓ| < λ against the jitter null would favour reaction. A centre at or above the flanks would favour shared timing. Paired tags with independently assigned callers would show whether the coincident voice is the other tagged whale.
