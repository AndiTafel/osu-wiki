---
stub: true
tags:
  - health drain rate
  - passive drain rate
---

# HP drain rate (lazer)

::: alert-note
**Note:** For the osu!(stable) version of this article, see [HP drain rate](/wiki/Beatmap/HP_drain_rate)
:::

::: alert-note
**Note:** For health as a gameplay mechanic, see [Health](/wiki/Gameplay/Health)
:::

::: alert-note
**Note:** For regulations surrounding HP drain rate, see [Ranking criteria](/wiki/Ranking_criteria)
:::

**HP Drain** (***HP***) is a [beatmap](/wiki/Beatmap) difficulty setting that controls how much [health](/wiki/Gameplay/Health) is passively lost to health drain. It also affects how heavily a player is penalised for missing notes and how much health is gained back by accurately hitting [hit objects](/wiki/Gameplay/Hit_object).

HP ranges from 0 to 10 (extendable to 11 via the [Difficulty Adjust (DA)](/wiki/Gameplay/Game_modifier/Difficulty_Adjust) mod), where 10 (or 11) is the most punishing and 0 is the most lenient.

## Mechanics

### Passive drain rate

In some game modes, the HP value affects the passive drain rate, but the HP value itself does not directly determine how much health is lost per second. When loading a beatmap, the game simulates an all-Perfect playthrough and uses the health target corresponding to the HP value to derive a fixed drain rate for the entire beatmap.

No health is passively lost before draining starts, after the last note ends, or during breaks. The passive drain rate is not recalculated because of MISSes, decreased accuracy, or lower current health, but it may be adjusted in sync with the game speed when using rate-changing mods.

The method used to calculate the passive drain rate differs between game modes.[^HealthProcessor]

### osu!

<!-- TODO: The amount of health recovery by the Spinner needs to be confirmed -->

In [osu!](/wiki/Game_mode/osu!), the HP value affects both the passive drain rate and the judgement penalties/rewards.

This mode uses a newer derivation method to calculate the passive drain rate (when the `Classic health` option of the Classic mod is enabled, it uses the same algorithm as osu!catch instead): at HP values of 0, 5 and 10, the minimum health an all-Perfect simulation is allowed to reach is approximately 99%, 90% and 40%, respectively. The game first assumes a drain rate and simulates the entire beatmap; if the minimum health is below the target, it lowers the rate, and if it is above the target, it raises the rate, halving the adjustment size each time until the error is no more than 1 percentage point. The simulation only calibrates base judgement recovery and does not include combo bonuses.[^DrainingHealthProcessor]

When the [Classic (CL)](/wiki/Gameplay/Game_modifier/Classic) mod is not enabled, or the `Classic health` and `No slider head accuracy requirement` settings are not enabled, the health recovery amounts for GREAT, OK and MEH are fixed at +3.00%, +1.10% and +0.20%, respectively, and are not affected by the HP value. [Slider ticks](/wiki/Gameplay/Hit_object/Slider/Slider_tick) give +1.5%, while [slider reverses](/wiki/Gameplay/Hit_object/Slider/Repeat_slider) and [tails](/wiki/Gameplay/Hit_object/Slider/Slidertail) give +2%. [Slider heads](/wiki/Gameplay/Hit_object/Slider/Sliderhead) are judged like [hit circles](/wiki/Gameplay/Hit_object/Hit_circle).[^OsuHealthProcessor]

When the Classic mod is enabled with its default `Classic health` and `No slider head accuracy requirement` settings, the base recovery amounts for successful judgements are multiplied by `HpMultiplierNormal` (this multiplier is obtained from the drain rate calibration process and may be greater than 1). Slider heads are then judged as large ticks, restoring 2%; when the entire slider ends, an additional judgement is settled according to how many of its parts were hit and restores the corresponding health: GREAT (+3%) if all parts were hit, OK (+1.1%) if at least half but not all were hit, MEH (+0.2%) if fewer than half were hit, and MISS if none were hit.[^OsuLegacyHealthProcessor]

The health penalty for MISS is affected piecewise linearly by the HP value:[^DifficultyRange] -3% at HP 0, -12.5% at HP 5 and -20% at HP 10. Missing a slider tick or a reverse costs less: -2%, -7.5% and -14% at HP 0, 5 and 10, respectively. Dropping a slider tail costs no health.[^OsuHealthProcessor]

Completing a [combo](/wiki/Beatmapping/Combo) grants extra health when the last object in the group is hit, based on the group's performance. If every object in the group was a GREAT (a [Geki](/wiki/Gameplay/Judgement/Geki)), it restores an additional 7% health. If an OK (a [Katu](/wiki/Gameplay/Judgement/Katu)), a missed slider tick or reverse, or a missed slider tail occurred but no MEH or MISS occurred, it restores an additional 5% health. If a MEH or MISS occurred, it restores an additional 3% health.

### osu!taiko

<!-- TODO: Quantify the relationship between the penalties/rewards and the value -->

In [osu!taiko](/wiki/Game_mode/osu!taiko), there is no passive health drain. The HP value scales both the health gained from hits and the health lost on misses. The higher it is, the less each hit gives back and the more each miss takes away.[^TaikoHealthProcessor]

### osu!catch

In [osu!catch](/wiki/Game_mode/osu!catch), the HP value affects both the passive drain rate and the health changes from judgements.

This mode uses a legacy trial calculation to derive the passive drain rate, and three conditions must be satisfied at the same time. Taking HP=5 as an example: the lowest health during the simulation must not be below 80%, the ending health must not be below 90%, and the average recovery margin must not be below 2%.

The algorithm starts from a candidate rate of `0.00025/ms`; if the simulation fails, it multiplies the rate by 0.96 or 0.94 and tries again. If the ending health or recovery margin is insufficient, it also multiplies `HpMultiplierNormal` by 1.01 to improve the health restored by successful judgements. The final candidate value is adopted only once all three conditions are satisfied.[^LegacyDrainingHealthProcessor]

Catching fruit restores health:

Missing a [fruit](/wiki/Gameplay/Hit_object/Fruit) or a [large droplet](/wiki/Gameplay/Hit_object/Juice_stream#drop) costs the same as a MISS in osu!: -3% at HP 0, -12.5% at HP 5 and -20% at HP 10. Missing a [small droplet](/wiki/Gameplay/Hit_object/Juice_stream#droplet) or a [banana](/wiki/Gameplay/Hit_object/Banana) costs no health and cannot cause a fail.[^CatchHealthProcessor]

### osu!mania

In [osu!mania](/wiki/Game_mode/osu!mania), the HP value only affects the health changes caused by judgement results (there is no passive drain over time). The exact values are shown in the table below:[^ManiaHealthProcessor]

| Judgement (`HitResult`) | Object type (`HitObject`) | General formula | HP = 0 | HP = 5 | HP = 10 | HP = 11 |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| PERFECT | Any | `(0.0055 - HP * 0.0005) * 100%` | +0.55% | +0.30% | +0.05% | **0.00%** |
| GREAT | Any | `(0.0050 - HP * 0.0005) * 100%` | +0.50% | +0.25% | **0.00%** | -0.05% |
| GOOD | Any | `(0.0040 - HP * 0.0004) * 100%` | +0.40% | +0.20% | **0.00%** | -0.04% |
| OK | Any | `0` | **0.00%** | **0.00%** | **0.00%** | **0.00%** |
| MEH | Any | `[-(HP + 1) * 0.0016] * 100%` | -0.16% | -0.96% | -1.76% | -1.92% |
| MISS | Normal [note](/wiki/Gameplay/Hit_object/Note) | `[-(HP + 1) * 0.0075] * 100%` | -0.75% | -4.50% | -8.25% | -9.00% |
| MISS | Head or tail of a [hold note](/wiki/Gameplay/Hit_object/Hold_note) | `[-(HP + 1) * 0.00375] * 100%` | -0.375% | -2.25% | -4.125% | -4.50% |

## Mod effects

There are eleven mods that alter the HP drain rate when activated:

- [Easy (EZ)](/wiki/Gameplay/Game_modifier/Easy_(lazer)): Halves the HP value.
- [Hard Rock (HR)](/wiki/Gameplay/Game_modifier/Hard_Rock_(lazer)): Multiplies the HP value by 1.4, up to a maximum of 10.
- [Double Time (DT)](/wiki/Gameplay/Game_modifier/Double_Time_(lazer)) / [Nightcore (NC)](/wiki/Gameplay/Game_modifier/Nightcore_(lazer)): The HP value is not affected, but due to the 50% play speed increase, health drain occurs 50% faster.
- [Half Time (HT)](/wiki/Gameplay/Game_modifier/Half_Time_(lazer)) / [Daycore (DC)](/wiki/Gameplay/Game_modifier/Daycore): The HP value is not affected, but due to the 25% play speed decrease, health drain occurs 25% slower.
- [Wind Up (WU)](/wiki/Gameplay/Game_modifier/Wind_Up): The HP value is not affected, but the passive drain rate speeds up in sync with the increasing game speed.
- [Wind Down (WD)](/wiki/Gameplay/Game_modifier/Wind_Down): The HP value is not affected, but the passive drain rate slows down in sync with the decreasing game speed.
- [Adaptive Speed (AS)](/wiki/Gameplay/Game_modifier/Adaptive_Speed): The HP value is not affected, but the rate of passive HP drain will be adjusted in sync with changes in the play speed.
- [Classic (CL)](/wiki/Gameplay/Game_modifier/Classic): When `Classic health` is enabled, the osu! game mode uses the legacy algorithm to calculate the passive drain rate and the health recovery multiplier for successful judgements; when the option is disabled, it still uses the modern algorithm.
- [Difficulty Adjust (DA)](/wiki/Gameplay/Game_modifier/Difficulty_Adjust): Allows for manual adjustment of the HP value (range from 0–10 or up to 11 with `Extended Limits` enabled).

## References

[^HealthProcessor]: [`HealthProcessor` in osu!(lazer)'s source code](https://github.com/ppy/osu/blob/fbbb469a0f91864804a1bd2b1f39a03b020a8add/osu.Game/Rulesets/Scoring/HealthProcessor.cs)
[^DrainingHealthProcessor]: [`DrainingHealthProcessor` in osu!(lazer)'s source code](https://github.com/ppy/osu/blob/fbbb469a0f91864804a1bd2b1f39a03b020a8add/osu.Game/Rulesets/Scoring/DrainingHealthProcessor.cs)
[^OsuHealthProcessor]: [`OsuHealthProcessor` in osu!(lazer)'s source code](https://github.com/ppy/osu/blob/9f227ed28b6c8ba46dfea1f000f778d8b2827ad0/osu.Game.Rulesets.Osu/Scoring/OsuHealthProcessor.cs)
[^OsuLegacyHealthProcessor]: [`OsuLegacyHealthProcessor` in osu!(lazer)'s source code](https://github.com/ppy/osu/blob/fbbb469a0f91864804a1bd2b1f39a03b020a8add/osu.Game.Rulesets.Osu/Scoring/OsuLegacyHealthProcessor.cs), [`LegacyDrainingHealthProcessor`](https://github.com/ppy/osu/blob/fbbb469a0f91864804a1bd2b1f39a03b020a8add/osu.Game/Rulesets/Scoring/LegacyDrainingHealthProcessor.cs)
[^DifficultyRange]: [`IBeatmapDifficultyInfo` in osu!(lazer)'s source code](https://github.com/ppy/osu/blob/3c1c96f742e7aae2ff67a7361e058fe91ca3b955/osu.Game/Beatmaps/IBeatmapDifficultyInfo.cs)
[^TaikoHealthProcessor]: [`TaikoHealthProcessor` in osu!(lazer)'s source code](https://github.com/ppy/osu/blob/9f227ed28b6c8ba46dfea1f000f778d8b2827ad0/osu.Game.Rulesets.Taiko/Scoring/TaikoHealthProcessor.cs)
[^LegacyDrainingHealthProcessor]: [`LegacyDrainingHealthProcessor` in osu!(lazer)'s source code](https://github.com/ppy/osu/blob/fbbb469a0f91864804a1bd2b1f39a03b020a8add/osu.Game/Rulesets/Scoring/LegacyDrainingHealthProcessor.cs)
[^CatchHealthProcessor]: [`CatchHealthProcessor` in osu!(lazer)'s source code](https://github.com/ppy/osu/blob/9f227ed28b6c8ba46dfea1f000f778d8b2827ad0/osu.Game.Rulesets.Catch/Scoring/CatchHealthProcessor.cs)
[^ManiaHealthProcessor]: [`ManiaHealthProcessor` in osu!(lazer)'s source code](https://github.com/ppy/osu/blob/3c1c96f742e7aae2ff67a7361e058fe91ca3b955/osu.Game.Rulesets.Mania/Scoring/ManiaHealthProcessor.cs)
