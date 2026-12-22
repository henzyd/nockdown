class_name CombatConfig
extends Resource
## Tunables for the shot, focus draw and knockdown (docs/GDD.md §3).
## Values live in data/config/combat.tres; never hard-code them in scripts.

@export_group("Shot")
## Drag length (as a fraction of viewport width) that gives full power.
@export_range(0.1, 1.0, 0.01) var full_power_drag_ratio: float = 0.4
## Drags shorter than this many pixels are ignored (cancelled shot).
@export var min_drag_px: float = 24.0
## Launch speed at the shortest accepted drag, px/s.
@export var min_speed: float = 320.0
## Launch speed at full power, px/s.
@export var max_speed: float = 1800.0
## Shape of the power curve: 1 = linear, >1 = finer control on soft shots.
@export_range(0.5, 3.0, 0.05) var power_exponent: float = 1.25
## Arrow gravity multiplier (1 = project default gravity).
@export var arrow_gravity_scale: float = 1.0
## Arrow mass; with enemy mass this sets how hard a hit shoves.
@export var arrow_mass: float = 1.5

@export_group("Props")
## Arrow hits a standard wooden crate takes before it breaks.
@export var crate_hits_to_break: int = 3
@export var crate_mass: float = 2.0

@export_group("Aim preview")
## Fraction of the flight time drawn as the aim preview (sight line).
@export_range(0.05, 1.0, 0.01) var preview_fraction: float = 0.25
## Total simulated flight time used for the preview, seconds.
@export var preview_flight_sec: float = 2.0
## Number of preview dots across the drawn fraction.
@export var preview_dots: int = 8

@export_group("Focus draw")
## World time scale while drawing with focus left.
@export_range(0.05, 1.0, 0.01) var focus_time_scale: float = 0.3
## Seconds of real time the focus meter lasts while drawing.
@export var focus_capacity_sec: float = 3.0
## Real seconds after a shot before focus starts refilling.
@export var focus_refill_delay_sec: float = 1.0
## Focus regained per real second once refilling.
@export var focus_refill_rate: float = 1.0
