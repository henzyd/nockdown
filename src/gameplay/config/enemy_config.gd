class_name EnemyConfig
extends Resource
## Tunables for enemies, hit zones and the player's health (docs/GDD.md §3.2, §3.5).
## Values live in data/config/enemies.tres; never hard-code them in scripts.

@export_group("Damage")
## Damage one Blunt arrow deals before the zone multiplier.
@export var arrow_bite: float = 1.0
## Arrows slower than this (px/s) at impact deal no damage; they still shove.
@export var min_damage_speed: float = 350.0
@export var head_multiplier: float = 2.0
@export var chest_multiplier: float = 1.0
@export var legs_multiplier: float = 0.5
## Legs hits trip the enemy: no attacks or moving for this long.
@export var legs_stun_sec: float = 2.0
## Extra push on chest hits, as a multiple of the arrow's momentum.
@export var chest_shove_bonus: float = 0.6

@export_group("Health")
@export var dummy_health: float = 3.0
@export var archer_health: float = 3.0
@export var shield_health: float = 3.0
@export var runner_health: float = 2.0

@export_group("Peg archer")
## Seconds after the stage starts before the first wind-up.
@export var archer_first_shot_sec: float = 3.0
## Seconds between one shot and the next wind-up.
@export var archer_cooldown_sec: float = 4.0
## Visible glint before the shot (docs/GDD.md §3.2: 0.6 s).
@export var archer_windup_sec: float = 0.6
## Launch speed of enemy arrows, px/s.
@export var archer_shot_speed: float = 1150.0
## Random aim error either side, radians; keeps some shots near misses.
@export var archer_aim_error_rad: float = 0.04

@export_group("Runner")
## Walking speed along its patrol, px/s.
@export var runner_speed: float = 110.0

@export_group("Player")
@export var player_health: int = 3
## Health lost per enemy arrow that reaches the player.
@export var enemy_arrow_damage: float = 1.0
