# Progression: heroes, gear, difficulty and rewards (v0.1)

How a player gets stronger, how the levels push back, and why the two meet. Companion to
[GDD.md](GDD.md) §3–§5. Tunables live in `data/config/progression.tres` (defaults in
`src/meta/progression_config.gd`); heroes, the special-arrow store and the level arenas are data
files in `data/progression/`. Code is in `src/meta/` (player side) and `src/gameplay/model/`
(level side). Every rule below has a test in `tests/unit/`, and the pacing promises in §10 are
checked by a simulation of the whole climb. The design canvas shows the same numbers on
boards 15 (Heroes) and 16 (Progression).

**Words.** From now on a **level** is what older docs and code call a *stage*: one playable
arena with its waves of enemies. Class names such as `StageData` keep their old names until a
dedicated rename; new code, UI text and docs say level.

## 1. The idea in one page

* The player gets stronger from three sources: **gear** (bow, helmet, vest, quiver), one active
  **hero**, and the **special arrows** they own. All are bought with **coins**, which are earned
  by playing. Real money and tickets never touch stats (fair-play rule 8).
* Everything the player owns collapses into one number, **Power**. Every level has a **Threat**
  on the same scale. `Power ÷ Threat` is the **rating**: Easy, Fair, Hard or Wall.
* Threat rises with the level number: enemies get more health, weigh more (harder to shove),
  hit harder, shoot faster and aim better, and more of them arrive, in waves, up to a cap so the
  screen never fills.
* The curves are tuned so a player who never upgrades hits a wall at level 13, while a player
  who buys sensibly stays ahead of the threat. There is always a next upgrade in sight (§8).
* Special arrows are the sharpest reason to shop: each level shows which enemies it contains
  and which specials counter them; carrying matching specials adds up to +18% effective Power.

## 2. Player stats

Final stats are computed in `PlayerStats.compose(…)` from the build (`PlayerBuild.stats()`).

| Stat | What it does | Base | Source |
|---|---|---|---|
| `bite_mult` | Damage dealt by every arrow | ×1 | bow +4% per tier; hero |
| `shove_mult` | Arrow weight, so shove | ×1 | bow +1.2% per tier; hero |
| `speed_mult` | Launch speed | ×1 | bow +0.6% per tier; hero |
| `sight_mult` | Aim-preview length | ×1 | bow +3% per tier; hero |
| `focus_mult` | Focus-draw seconds | ×1 | hero |
| `max_health` | Hearts | 3 | vest +0.17 heart per tier; hero |
| `damage_taken_mult` | Share of enemy damage that lands | ×1 | helmet −1.33% per tier (cap −50% with hero); hero |
| `coin_mult` | Coins from level rewards | ×1 | hero (cap +15%) |
| `special_extra_uses` | Extra uses of every special per level | 0 | quiver tiers 1–3 |

Bow, helmet and vest each have **40 tiers** on one price curve:
`price(t) = round(90 × 1.19^(t−1), 5)`: tier 1 costs 90 coins, tier 10 costs 430, tier 20 costs
2,455, tier 30 costs 13,965 and tier 40 costs 79,540. Tiers 1–30 (the main road) cost 87,010
coins per slot; the master tiers 31–40 cost another 410,685, so there is always something to
save for. Health is in hearts and may be fractional; a part-heart still shows as a pip.

## 3. Heroes

Eight turned-wood archers (`data/progression/heroes.json`). One is active at a time; owned heroes
can be swapped freely. Heroes are **coins only** (never tickets) and stay small: the best is
worth about +18% Power at the start and +9% at tier 40, so gear is the main road. You are always
teal, so heroes differ by hat and accessory, not colour (`tools/art/heroes.py`).

| # | Hero | Look | Bonuses | Coins |
|---|---|---|---|---|
| 1 | Pip | Felt cap, brass feather | none (the starter) | 0 |
| 2 | Rook | Domed knight's helm, teal plume | +1 heart, −3% damage taken | 900 |
| 3 | Juniper | Wide-brim ranger hat, long feather | +25% sight, +10% focus | 1,800 |
| 4 | Wing | Leather flying cap and goggles | +8% speed, +15% focus | 3,200 |
| 5 | Anvil | Smith's cap, leather apron | +10% bite, +10% shove | 5,500 |
| 6 | Bell | Jester cap with bells | +20% focus, +5% coins | 8,500 |
| 7 | Marquis | Top hat and monocle | +12% coins, +10% sight | 12,500 |
| 8 | Starling | Brass crown with a star | +5% bite, +5% speed, +1 heart, −3% damage taken | 20,000 |

Every stat has a cap per hero (`HeroCatalog.STAT_CAPS`), checked by a test.

## 4. Special arrows

Blunt is free and unlimited. The 15 specials are listed on the Arrows board; Broadhead, Hook-line
and Splitter are free. The other twelve are bought with coins and **unlock by level reached**
(`data/progression/specials.json`), so the store grows as the player does:

| Level | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 | 45 | 50 | 55 | 60 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Special | Spring | Tack | Mallet | Feather | Saw | Drill | Ink | Balloon | Bolas | Magnet | Popper | Anchor |
| Coins | 500 | 650 | 800 | 1,000 | 1,250 | 1,500 | 1,800 | 2,200 | 2,600 | 3,200 | 3,900 | 4,800 |

**Counters.** Every special lists what it is good against: archers, shield bearers, runners,
dummies, crate stacks, high perches (enemies off the table) and iron crates. A level carries the
tags of what it contains (`LevelGenerator.tags_of`); each of the (up to three) equipped specials
that counters at least one tag adds **+6% effective Power** on that level, so up to +18%.

**Quiver.** Three upgrade tiers (800, 2,400 and 6,000 coins) each add one use to every special
and +3% Power.

## 5. Power, Threat and rating

```
offense = bite × (0.5 + 0.5 × shove) × √speed
defense = (max_health ÷ 3) ÷ damage_taken
utility = 1 + 0.15 × (sight − 1) + 0.2 × (focus − 1)
Power   = 100 × offense^0.6 × defense^0.4 × utility × (1 + 0.03 × quiver tier)
Effective power on a level = Power × (1 + 0.06 × matching specials, at most 3)
Threat(level) = 70 × toughness^0.6 × lethality^0.4
toughness = health × (0.5 + 0.5 × weight)
lethality = damage × (4 ÷ archer cooldown)^0.8 × accuracy × √(shooter cap ÷ 2)
rating = effective power ÷ Threat(level)
```

A new player has Power 100. Gear to tier 30 reaches about 390, to tier 40 about 540; with the
best hero, a full quiver and three matching specials a build reaches about 800.

| Rating | Meaning |
|---|---|
| ≥ 1.25 | **Easy** |
| 1.0 to 1.25 | **Fair** |
| 0.8 to 1.0 | **Hard**: upgrade or bring counters |
| < 0.8 | **Wall**: you need more power |

The rating predicts, it does not block: skill, the right special and a lucky shove still win a
Hard level. Nothing is ever locked behind Power.

## 6. Level difficulty

`DifficultyCurve.at(level)` returns a `LevelDifficulty`. One growth value drives it:
`g = 1 − e^(−(level−1)/70)` (0 at level 1, 0.5 at level 49, 0.9 at level 162, near 1 beyond),
plus a late factor that adds up to +90% health between levels 250 and 1,150 so the game never
goes slack.

| Level | HP × | Mass × | Damage × | Archer cooldown s | First shot s | Aim error rad | Enemy arrow px/s | Runner px/s | Threat |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 1.00 | 1.00 | 1.00 | 4.00 | 3.00 | 0.040 | 1150 | 110 | 70 |
| 10 | 1.53 | 1.13 | 1.07 | 3.77 | 2.83 | 0.037 | 1192 | 117 | 99 |
| 20 | 2.05 | 1.26 | 1.13 | 3.55 | 2.67 | 0.033 | 1232 | 123 | 128 |
| 50 | 3.22 | 1.55 | 1.28 | 3.04 | 2.30 | 0.026 | 1324 | 138 | 221 |
| 100 | 4.33 | 1.83 | 1.42 | 2.56 | 1.94 | 0.019 | 1411 | 152 | 333 |
| 200 | 5.14 | 2.04 | 1.52 | 2.21 | 1.68 | 0.014 | 1475 | 162 | 419 |
| 300 | 5.61 | 2.08 | 1.54 | 2.13 | 1.62 | 0.012 | 1490 | 164 | 455 |
| 600 | 7.29 | 2.10 | 1.55 | 2.10 | 1.60 | 0.012 | 1495 | 165 | 538 |

A wind-up never drops below 0.5 s, so shots stay readable. Weight makes enemies harder to shove,
which answers the heavy-arrow strategy. Damage × is what a hit costs the player, in hearts,
before the helmet.

### How many enemies, and the screen cap

| Rule | Formula | Level 1 | 30 | 60 | 100 |
|---|---|---|---|---|---|
| Enemies per level | min(8, 3 + level ÷ 10) | 3 | 6 | 8 | 8 |
| Alive at once ("screen cap") | min(5, 3 + level ÷ 25) | 3 | 4 | 5 | 5 |
| Shooting at once ("shooter cap") | min(4, 2 + (level−1) ÷ 30) | 2 | 2 | 3 | 4 |
| Waves | ceil(enemies ÷ screen cap) | 1 | 2 | 2 | 2 |
| Elite enemies | 0 before level 20, then 1 + (level−20) ÷ 40, at most 4 | 0 | 1 | 2 | 3 |

So the screen holds at most five figures and four shooters, however far the player goes. More
enemies come as a second wave 1.2 s after the first is down, never all at once. Archers in the
same wave start their first shot 0.8 s apart so they never fire together. An elite has ×1.5
health and ×1.2 weight (drawn with a brass-edged health bar).

## 7. Which enemies, and generated levels

Enemy types unlock by level: dummy 1, archer 2, shield bearer 3, runner 6; dummies stop after
level 6; never two runners in one wave. `LevelComposer` picks the mix, always inside the caps.

Levels 1–10 are hand-made (`data/stages/`). From level 11 on, `LevelGenerator` builds a level
from one of six **arenas** (`data/progression/arenas.json`: surfaces, crate stacks and slots
where enemies may stand), places runners and archers on slots that suit them (a patrol; in range
of the player), keeps crate stacks for the first wave, and picks a trick shot. Generated levels
pass the same `StageValidator` as hand-made ones (tests check levels 11–700 on three seeds), and
the same level number always gives the same level, so a retry is fair. Level ids are `gen_0011`
and so on; `LevelCatalog` maps level numbers to ids.

## 8. Coin rewards

`coins = round((30 + 14 × level^0.85) × (1 + 0.2 × (stars − 1)) × coin_mult)`, paid in full on
the first clear and at 40% on replays. A one-star clear pays 44 coins at level 1, 209 at level
20, 732 at level 100, 1,815 at level 300 and 3,248 at level 600. A defeat pays nothing; a replay
still pays, so grinding an old level is always an option and never the only one.

For a typical player the cheapest next gear tier costs under one level of income early, about two
to five levels around levels 150–300, and about ten deep into the late game.

## 9. Upgrade advice

`UpgradeAdvisor` ranks everything the player could buy by **power gained on this level per coin**
(gear tiers, the quiver, heroes, and unlocked specials that counter the level) and returns the
top three. The level HUD shows `Power · level threat · rating`; the defeat panel shows one line,
only on Hard or Wall levels: "This level is Wall for your build. Best next buy: Bow tier 1
(+4 Power, 90 coins), 60 more to go." It never nags and never blocks.

## 10. Pacing targets (checked by `tests/unit/test_progression_balance.gd`)

The simulation plays levels 1–600 on paper: a player who always buys the best value, against the
real curves, prices and rewards. It treats a level as cleared when the player's Power (times a
skill factor) meets the Threat.

* A player who never upgrades is walled at level 13.
* The first purchase comes within two levels.
* A strong player (rating ≥ 1) never waits. A typical player (needs 11% over the threat) replays
  35 times in 600 levels and never more than 7 in a row; a weaker one (25% over) 241 times, never
  more than 25 in a row. Everyone finishes level 600: nobody is permanently stuck.
* Gear never maxes before level 450, so coins keep their meaning to the end of the climb.
* Maxed gear alone cannot meet level 1,000: heroes, the quiver and counters are what make the
  late game possible, which is why they are worth buying.
* Threat never decreases from one level to the next; caps (5 alive, 4 shooting, 8 in all) hold
  at every level; generated levels 11–700 always validate.

## 11. Map rotation

The backdrop is chosen by level number, never shuffled: `map = ((level − 1) ÷ 10) mod 60`
(`MapRotation`, tested). After map 60 (levels 591–600) it starts again at map 1. The 60 maps
are on board 8 of the design canvas; the art is not yet in the game.

## 12. Fair play

Coins only buy gear, heroes and special arrows; they are never sold. Tickets (paid) buy looks
only. No level requires a purchase: a level that feels like a wall can be cleared with skill,
or by replaying earlier levels for coins. Hero bonuses are capped; the active hero is the only
one that counts.

## 13. Files

| Piece | File |
|---|---|
| Tunables | `src/meta/progression_config.gd`, `data/config/progression.tres` (`Config.progression`) |
| Gear, stats, build | `gear.gd`, `player_stats.gd`, `player_build.gd` in `src/meta/` |
| Heroes, specials | `hero_spec.gd`, `hero_catalog.gd`, `special_spec.gd`, `special_catalog.gd`; data in `data/progression/` (`Config.heroes`, `Config.specials`) |
| Rewards, advice, maps | `level_rewards.gd`, `upgrade_advisor.gd`, `map_rotation.gd` |
| Difficulty and levels | `difficulty_curve.gd`, `level_difficulty.gd`, `power_model.gd`, `level_plan.gd`, `level_composer.gd`, `level_generator.gd` in `src/gameplay/model/`; `level_catalog.gd` in `src/stages/` |
| Saving | `PlayerProgress` holds the build and `highest_level`; save version 2 |
| In the level | `stage.gd` (stats, waves, coins, HUD line), `StageBuilder.spawn_wave`, `ResultPanel` |
| Shop and briefing | Words and rows: `shop_model.gd`, `level_briefing.gd`, `tag_words.gd` in `src/meta/` (pure, tested). Loadout: `loadout_model.gd`. Screens: `shop_screen.gd`, `briefing_screen.gd`, `result_panel.gd` in `src/ui/screens/`; `shop_row.gd`, `coin_chip.gd`, `loadout_picker.gd`, `loadout_tile.gd` in `src/ui/components/` |

## 14. The shop and the level briefing

**Briefing.** Before every level starts (`Stage.show_briefing`, off in headless runs) the level is
frozen behind a card: the level number and name, Power against Threat as two bars on one scale,
the rating pill and its one-line verdict, who is in it and how many waves, the +% Power the
carried arrows add, and the top `UpgradeAdvisor` option with how many coins are missing. On the
right is the **loadout picker** (`LoadoutPicker`, rules in `LoadoutModel`): Blunt plus three
slots and every special as a tile, a teal tick on each that counters the level (carried or left
at home), Suggest, and a tap on an unbought arrow opens the shop's Arrows tab. Changing the
loadout redraws the counter bonus at once and needs no rebuild: the level refills its quiver on
Start. Teaching levels (1–5) name their own arrows; from level 6 the player picks and show them read-only (docs/ARROWHEADS.md). Start is always there; the rating never
blocks. **Shop** opens the shop over it; if anything was bought the level is rebuilt so the new
stats count from the first shot.

**Shop.** Tabs Gear (bow, helmet, vest, quiver: tier, next price, stat change, Power gained),
Heroes (all eight: bonuses, Buy or Select, Active), Arrows (all 15 specials: counters, uses per
level, unlock level, Buy, Equip up to three, Unequip). Every purchase is a `PlayerBuild` call, so
the rules are the tested ones. The coin balance chip is in the header on every tab and never
scrolls; every button is at least 110 px (48 dp) tall. A purchase is refused only for coins, a
level not yet reached, or an item already owned or maxed, never for Power. The result panel has a
**Shop** button on a clear and on a defeat; after it closes the purse and the defeat hint refresh.
