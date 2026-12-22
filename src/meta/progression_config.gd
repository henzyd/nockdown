class_name ProgressionConfig
extends Resource
## Tunables for gear, power, level difficulty and rewards (docs/PROGRESSION.md).
## Values live in data/config/progression.tres; never hard-code them in scripts.

@export_group("Gear")
## Highest tier of the bow, helmet and vest.
@export var gear_tier_cap: int = 40
## Coins for tier 1; each tier costs `price_growth` times the one before.
@export var price_base: float = 90.0
@export var price_growth: float = 1.19
## Prices are rounded to a multiple of this.
@export var price_round: int = 5
@export var bow_bite_per_tier: float = 0.04
@export var bow_shove_per_tier: float = 0.012
@export var bow_speed_per_tier: float = 0.006
@export var bow_sight_per_tier: float = 0.03
## Hearts added per vest tier (the base is EnemyConfig.player_health).
@export var vest_hearts_per_tier: float = 0.17
## Share of enemy damage removed per helmet tier.
@export var helmet_reduction_per_tier: float = 0.0133
## Gear and hero reductions together never exceed this.
@export var reduction_cap: float = 0.5
## Quiver tiers: each adds one use per special and `quiver_power_per_tier` Power.
@export var quiver_prices: PackedInt32Array = PackedInt32Array([800, 2400, 6000])
@export var quiver_power_per_tier: float = 0.03

@export_group("Heroes")
## The total coin bonus from a hero never exceeds this.
@export var hero_coin_cap: float = 0.15

@export_group("Power")
@export var power_base: float = 100.0
@export var offense_exponent: float = 0.6
@export var defense_exponent: float = 0.4
@export var sight_weight: float = 0.15
@export var focus_weight: float = 0.2
## Effective Power gained per equipped special that counters the level's enemies.
@export var counter_bonus: float = 0.06
@export var counter_cap: int = 3
## Rating (effective power / threat) at or above these is Easy, Fair or Hard; below Hard is a Wall.
@export var rating_easy: float = 1.25
@export var rating_fair: float = 1.0
@export var rating_hard: float = 0.8

@export_group("Level difficulty")
## Levels for the growth curve to reach 63% (g = 1 - e^(-(level-1)/tau)).
@export var growth_tau: float = 70.0
## Threat at level 1, on the Power scale (a new player has 100).
@export var start_threat: float = 70.0
@export var hp_gain: float = 4.4
@export var mass_gain: float = 1.1
@export var damage_gain: float = 0.55
@export var cooldown_drop_sec: float = 1.9
@export var first_shot_drop_sec: float = 1.4
@export var aim_error_drop: float = 0.028
@export var shot_speed_gain: float = 0.3
@export var windup_drop_sec: float = 0.1
## A wind-up is never shorter than this, so shots stay readable.
@export var windup_floor_sec: float = 0.5
@export var runner_speed_gain: float = 0.5
@export var late_start_level: int = 250
@export var late_hp_per_level: float = 0.001
@export var late_hp_cap: float = 0.9
@export var max_enemies: int = 8
@export var screen_cap_max: int = 5
@export var shooter_cap_max: int = 4
@export var elite_start_level: int = 20
@export var elite_every_levels: int = 40
## Never more elites than this in one level, so they stay special.
@export var elite_cap: int = 4
@export var elite_hp: float = 1.5
@export var elite_mass: float = 1.2
## Archers in one wave start this many seconds apart.
@export var shot_stagger_sec: float = 0.8

@export_group("Rewards")
@export var reward_base: float = 30.0
@export var reward_scale: float = 14.0
@export var reward_exponent: float = 0.85
## Extra share of the reward per star beyond the first.
@export var star_bonus: float = 0.2
@export var replay_fraction: float = 0.4

@export_group("Maps")
## Levels per backdrop map and the number of maps before the order wraps.
@export var levels_per_map: int = 10
@export var map_count: int = 60
