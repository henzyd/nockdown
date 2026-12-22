# Nockdown — Game Design Document (v0.1)

> **Terminology:** a *level* is what this document and older code call a *stage*. New text says level.
> How levels get harder, and what the player buys to keep up, is in [PROGRESSION.md](PROGRESSION.md),
> which supersedes the counts in §3.6 (3 to 5 enemies) and the stage-count language in §3.4.

Text companion to the [design canvas](https://claude.ai/artifact/AKMW4wAq8Ffq9z8oxXee6a).
The canvas is the source of truth for look and layout; this file is the source of
truth for rules and numbers. Tunables live in `data/config/`.

## 1. Pitch and pillars

Pull, loose, topple. A 2D physics archery game where every arrow pushes back.
Landscape phone, one finger, stages of 45 to 90 seconds.

1. **Every arrow moves the world.** Knockback, not just damage.
2. **Calm aim, tense world.** Drawing the bow slows time while focus lasts.
3. **Bite-sized stages.** 3 to 5 targets, instant free retry.
4. **Fair to the player.** No entry fees, no ads after a loss, no paywall on progress.

## 2. Core loop

Pick a stage → draw (time slows) → loose → topple → earn stars, coins, parts →
build in the Workshop → harder stages and new regions.

## 3. Combat

### 3.1 The shot (`ShotModel`, `FocusMeter`, `combat.tres`)

- Drag back from anywhere on the screen (buttons excepted). Direction sets angle,
  length sets power; release looses. Left-hand mode mirrors it.
- Power rises smoothly up to a drag of 40% of viewport width (`full_power_drag_ratio`),
  with a curve (`power_exponent`) that keeps soft shots useful.
- Aim preview shows only the first 25% of the flight (`preview_fraction`). The bow's
  Sight stat lengthens it.
- Focus draw: while drawing, world time runs at 0.3× (`focus_time_scale`) for up to
  3 s of real time; refills 1 s after release at 1 s per s.
- Clash: an arrow that meets an incoming arrow or bomb knocks it out of the air.

### 3.2 Knockdown

- Arrows have Weight (shove) and Bite (damage); enemies have Footing and health.
- Head = most damage, chest = most shove, legs = trip (2 s stun).
- Out of the stage (falls off, into water, off the table) = out, whatever its health.
  Toppled and staying down = out (greybox rule: tilted past 1.1 rad for 0.6 s).
- The player never falls; enemy shots wind up visibly (glint, then 0.6 s).
- Numbers (`data/config/enemies.tres`): a Blunt arrow bites for 1; head ×2, chest ×1
  (plus an extra shove), legs ×0.5 and a 2 s trip. Arrows slower than 350 px/s at impact
  only shove. Each arrow deals damage once. Health: dummy 3, archer 3, shield bearer 3,
  runner 2. Health 0 = out, like falling.
- Player: 3 health; each enemy arrow that lands costs 1. Enemy arrows fly through enemies
  and clash with the player's arrows in the air. Defeat → tap to retry, no ads.

### 3.3 Props and stacks

Stacks are real physics: knock an enemy off its blocks and they wobble; shoot the
base and everything above falls. Falling props hurt enemies, never the player.

| Prop | When shoved | Breaks after |
|---|---|---|
| Wooden crate | Topples | 3 arrow hits (`crate_hits_to_break`) |
| Iron-bound crate | Topples | Never |
| Stone block | Barely moves | Never |
| Plank | See-saws | 2 hits |
| Rope | Swings | 1 hit (cut) |
| Paper lantern | Swings | 1 hit, then falls |
| Barrel | Rolls | 3 hits; powder barrels burst (area shove) |

### 3.4 Arrowheads

Blunt (unlimited, big shove) is always carried. Before each stage the player picks
**three specials**; their few uses **refill every stage**. There are **15 specials**:
Broadhead, Hook-line and Splitter are free from the start; the other twelve (Spring, Tack,
Mallet, Feather, Saw, Drill, Ink, Balloon, Bolas, Magnet, Popper, Anchor) are bought in the
store with **coins earned by playing**, never with real money or tickets (fair-play rule).
A new head reaches the store every 5 levels (levels 5 to 60); prices from 500 to 4,800 coins
(`data/progression/specials.json`). Full list, effects, uses and prices:
[docs/ARROWHEADS.md](ARROWHEADS.md) and the canvas's Special arrows page (decided 2026-12-22;
prices from the progression store, `data/progression/specials.json`).

M1 numbers (`data/config/arrowheads.tres`): Blunt ×1 weight, ×1 bite, unlimited.
Broadhead ×0.6 weight, ×2 bite, 3 uses per stage. A spent special falls back to Blunt.
The selector is a compact row of 110 px buttons in the top-right corner (the smallest
size that meets the 48 dp touch rule); a draw starts anywhere else. It is hidden when a stage carries only Blunt. Stage files can set which
arrowheads they carry; new arrowheads are taught alone, like enemies (Broadhead: stage 5).

### 3.5 Enemies (launch)

| Enemy | Behaviour (M1) |
|---|---|
| Training dummy | Stands still. Stage 1 only |
| Peg archer | Waits 3 s, glints, winds up 0.6 s, shoots at the player; 4 s between shots. Stun or a topple cancels the wind-up |
| Shield bearer | Front shield blocks damage but not the shove; the head and back are open |
| Runner | Walks its patrol (110 px/s), keeping its balance; a hit staggers it, a leg hit trips it |

Launch roster: Peg archer · Shield bearer · Lobber · Runner · Balloon rider · Stilt walker ·
Boss: tower captain (dismantle its tower). One new threat per stage, taught alone
first; never two new threats together.

### 3.6 Stages and stars

3 to 5 enemies over 1 or 2 waves. Stars: clear · no hits taken · the stage's trick
shot. A defeat earns none; stars add up across attempts (earn "no hits" on one try and
the trick on another). Trick shots must be detectable, so each stage picks one of:
knock down N enemies with one arrow · hit an archer mid wind-up · land a head, chest or
leg hit on a given enemy type · clear in N arrows or fewer. The result panel names the
trick under its star and marks first-earned stars "New!". Defeat shows the stage hint and
"Try again" only. A new mechanic every 5 stages; boss at stage 20 of each region.

## 4. Gear

Six slots, all visible on the figure: bow, 3 arrowheads, helmet, vest, charm.

| Slot | Changes | Earn | Coins | Tickets (paid) |
|---|---|---|---|---|
| Bow | Draw, Sight, Steady | Boss frames; crafted rares | Shop frames, upgrades | Looks only |
| Arrowheads | Uses per stage | 3 free; the rest in the store as regions open | New heads, more uses | Trails only |
| Helmet | Less head damage | Star milestones | 3 tiers/region | Looks only |
| Vest | More health | Gauntlet milestones | 3 tiers/region | Looks only |
| Charm | One perk | Daily streaks | — | — |

## 5. Economy and monetisation

- **Coins** (play only) → upgrades. First upgrade affordable after two stages.
- **Parts** (play only) → crafting.
- **Tickets** (earned slowly, or bought) → cosmetics, extra daily tries, one Gauntlet
  continue per run. Never stats.
- Rewarded ads only, opt-in, at most 5 a day, never on the defeat screen.
- Supporter pack (one-time): rewarded bonuses without ads plus a cosmetic set.
- Theatre season (6 weeks): free and paid tracks, cosmetics and tickets only.
- Cloud save from day one.

## 6. Modes

Campaign (20 stages per region) · Gauntlet (endless) · Daily trick shot · Duel (two
players, one phone). Online versus: not at launch.

## 7. Look

Tabletop toy theatre: turned-wood peg figures, painted card backdrops, red curtains,
brass hardware. Palette: paper #F3ECDF, ink #1E2230, maple #C98A4B, walnut #6B4226,
curtain red #C8401F (enemies), teal #17706E (player), brass #D9A441, night #2B3A67.
Fonts: Bricolage Grotesque (display), Inter (UI). No blood; figures chip and clatter.

Regions: Workshop bench · Paper harbour · Clockwork tower · Snow fair · Moonlit stage.
