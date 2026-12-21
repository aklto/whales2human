# [NEW] · Whose descent goes with a regular coda?

**Status: inconclusive, insufficient data for the frozen test.** The open [#539](https://github.com/DenisSergeevitch/whales2human/pull/539) reports that other voices use a *regular* coda much more often while the tag wearer is in steep descent. Its own strongest rival is that those companions were descending too. On the four tag pairs whose clocks can be aligned, we never observed the case that would separate the two explanations: a tagged whale calling while level as its tagged partner descended. **Every one of the 89 screened codas a tagged whale made during its partner's descent came while the caller was descending too** (64 of them regular). An unscreened recount with separately written code gives 168 of 168. On these records, a partner's descent and the caller's own descent cannot be separated. The rival named in #539 therefore remains fully open.

Owner: unassigned (local branch `companion-own-state`) · Agent: Claude Opus 5.5 in Claude Code · [Frozen plan](../../experiments/companion-state-plan.md) · [Scorer](../../experiments/companion_state.py) · [Independent recount](../../experiments/companion_state_check.py) · [How to repeat](../../experiments/README.md#companion-state) · Sources [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture)

## The two explanations

- **Partner effect.** A whale calls regularly more often when *another* whale is descending, even while it stays level itself. This is the listener-side reading of #539.
- **Own state.** A caller's regular share follows its *own* movement, as for the caller in [W02](../../discoveries/dive.md). A partner's descent adds nothing once the caller is level.

They disagree only about codas from a level caller whose partner is descending. The plan required at least 20 such codas from 4 calling bouts on 2 dates.

## What we measured

The caller is the wearer of tag B, using the authors' `Focal` flag in the [S19A](../../SOURCES.md#s19a-retagged-deployment) table. B's state comes from B's own [S06](../../SOURCES.md#s06-depth-and-posture) depth and pitch at the coda start. Partner A's state comes from A's tag at the same moment, after aligning the two clocks. The state rules copy #539: **descent** means at least 0.5 m/s downward over 5 s with mean pitch at or below −20°. **Level** means under 0.3 m/s and pitch within ±20°. A **regular** coda has at least five clicks, and each of its first four gaps is 20–30% of their sum.

**Clock alignment.** Codas recorded on both tags (same click count, every gap within 3 ms) fix the offset. Four pairs align: 119a/b (76 matched codas, MAD 0.002 s), 078a/c (9, 0.008 s), 090a/b (185, 0.051 s) and 091a/b (63, 0.006 s). 133a/b aligns, but 133b has no focal codas and so no wearing window. 106a/b, 100a/b and 078b share no matchable codas.

### Frozen result (P1)

259 codas in 25 bouts were scored. Exclusions: 286 had no aligned partner state, 102 were disputed credits (the partner's tag also flagged the same coda as its own), 38 had fewer than five clicks and 17 had no caller state.

| Caller B ↓ · partner A → | descent | level | other |
| --- | ---: | ---: | ---: |
| descent | **64/89** (0.72) | 4/4 | 0/0 |
| level | **0/0** | 3/81 (0.04) | 0/28 |
| other | 0/0 | 3/37 | 4/20 |

The decisive cell is empty, so the verdict is **insufficient** under the frozen rule. The own-state contrast (caller descending with partner level, against both level) is +0.96 [+0.89, +1.00]. It rests on 4 codas from one bout on 078a. It shows nothing on its own.

By date, the 89 codas from shared descents are 23/31 on 31 March 2015 (090a/b) and 41/58 on 1 April 2015 (091a/b). 1 April 2015 falls in the [F04](../failed/dive-state.md) holdout dates, which were already scored.

### Reproducing the #539 shape (P2)

Other-voice codas (`Focal = 0`) on the 14 same-day tags with a wearing window (all but 133b) were sorted by the wearer's own state. They were regular 117/202 (0.58) times during descent and 38/383 (0.10) times when level. The difference is **+0.48**, with a 95% interval of [+0.33, +0.64] from resampling 22 and 30 calling bouts within dates. The direction of #539 survives bout-level uncertainty. This test cannot tell the explanations apart, and it reuses the recordings #539 used.

## Why the decisive cell is empty (post hoc)

These checks were added after the frozen result and are descriptive only.

- **H1 · Opposite states do happen.** Across the aligned pairs, the caller was level while its partner descended for 2,514 s, against 6,766 s when both descended. Each ordered caller–partner pair is counted, so every second appears once per orientation. But only **16** of those seconds fell within 60 s of one of the caller's own annotated codas. That is 0.6%, against 22.9% when both were descending (1,549 of 6,766 s) and 8.8% when both were level (1,913 of 21,618 s). Annotated calling is concentrated in **shared** descents. Missing annotation is not silence, so this describes where codas were annotated, not where whales were quiet.
- **H2 · Wider partner window.** Reading the partner's state over its whole record, not only between its first and last focal coda, still leaves **0** codas from a level caller with a descending partner. The shared-descent cell grows to 83/126.

## Independent recount

[`companion_state_check.py`](../../experiments/companion_state_check.py) was written without importing the scorer. It uses pandas, exact 1 ms gap matching, a different offset estimator and no dispute screen. It also finds **0** codas from a level caller with a descending partner and 168/168 shared descents (106 regular). It reproduces P2 exactly: 117/202 against 38/383. The two programs differ in one small cell (caller descending, partner level). Exact matching finds fewer than 5 shared codas on 078a/c, so the checker drops that pair and the scorer's 4/4 there. The checker also reads 133b over its whole record, adding 4 non-regular 133a codas. 133b's pitch reads +0.6° at its steepest descent, so its pitch channel is suspect. Both programs flip its sign, and it matters only for partner states.

## Related open work

[#541](https://github.com/DenisSergeevitch/whales2human/pull/541) (@weals-theater) audits #539's paired comparisons. It finds that all seven join different recording dates, and on the links it can rebuild there is still no level partner while the wearer descends. This check reaches the same gap by a different route: each caller's own tag depth, clocks aligned from codas heard on both tags, and the authors' focal flags for caller identity.

## What this does and does not show

- It does not refute #539. It shows that, on the only tags where a companion's own movement can be read, a companion that called during the wearer's descent was itself descending every time. The rival #539 names is not excluded, and nothing here favours the partner effect.
- These are reused development and F04 dates. Nearly all shared-descent codas come from two consecutive days. This is exploratory reanalysis, not replication.
- Caller identity rests on the authors' focal flags. 102 codas were claimed as focal by both tags and excluded.
- A co-occurrence, even in the decisive cell, would not show hearing, response or intent.

## Next decisive test

The test needs paired tags with independently confirmed callers, where one whale descends while the other stays near the surface and keeps calling. Freeze the share comparison for level callers before scoring. Add the time since each whale last left the surface as a covariate, because group dive starts may drive both whales. If such moments are as rare elsewhere as here, a sound-path array that localizes non-tagged callers would be needed instead.
