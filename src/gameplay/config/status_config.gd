class_name StatusConfig
extends Resource
## Numbers for the statuses special arrows leave on enemies
## (docs/ARROWHEADS.md, Statuses). Values live in data/config/statuses.tres.

@export_group("Slowed")
## Wind-up and the wait between shots take this many times longer.
@export var slowed_time_scale: float = 1.6
@export var slowed_walk: float = 0.5

@export_group("Chipped")
## Damage taken is multiplied by this while chipped.
@export var chipped_damage_taken: float = 1.5

@export_group("Flinching")
## Seconds each flinch adds to the wait before the next shot.
@export var flinch_delay_sec: float = 1.0

@export_group("Inked")
## Shots that fly wild after one ink hit.
@export var inked_shots: int = 2
## Extra aim error on an inked shot, radians either side (about 20°).
@export var inked_error_rad: float = 0.35

@export_group("Lifted")
## Upward pull while lifted, as a multiple of gravity (negative rises).
@export var lifted_gravity_scale: float = -0.18
## Fastest it rises, px/s.
@export var lifted_max_rise: float = 90.0

@export_group("Squashed")
@export var squashed_height: float = 0.7
@export var squashed_walk: float = 0.5
@export var squashed_windup_scale: float = 1.3

@export_group("Tangled")
## A figure moving faster than this (px/s) when tangled topples.
@export var tangled_topple_speed: float = 30.0
