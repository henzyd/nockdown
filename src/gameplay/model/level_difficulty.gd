class_name LevelDifficulty
extends RefCounted
## How hard one level is: the boost every enemy gets and the caps on how many
## arrive (docs/PROGRESSION.md §6). Built by DifficultyCurve.at(level).

var level := 1
## 0 at level 1, rising toward 1; the one value the curves share.
var growth := 0.0
## Multipliers on the base EnemyConfig numbers.
var hp_mult := 1.0
var mass_mult := 1.0
var damage_mult := 1.0
## Absolute values (seconds, radians, px/s).
var cooldown_sec := 4.0
var first_shot_sec := 3.0
var windup_sec := 0.6
var aim_error_rad := 0.04
var shot_speed := 1150.0
var runner_speed := 110.0
## Counts and caps.
var enemy_total := 3
var screen_cap := 3
var shooter_cap := 2
var elite_count := 0
var elite_hp_mult := 1.5
var elite_mass_mult := 1.2
var shot_stagger_sec := 0.8
## The level's Threat, on the same scale as Power.
var threat := 60.0
## Toughness and lethality, the two halves of Threat.
var toughness := 1.0
var lethality := 1.0


## Waves needed so no more than `screen_cap` enemies are alive at once.
func wave_count() -> int:
	return ceili(float(enemy_total) / float(screen_cap))
