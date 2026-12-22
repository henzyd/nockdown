class_name ArcherBrain
extends RefCounted
## When a peg archer shoots: wait, wind up with a visible glint, loose, cool
## down, repeat (docs/GDD.md §3.2). Anything that stops the archer acting
## (stun, topple) cancels a wind-up; it then needs a full wind-up again.

enum State { WAITING, WINDING_UP }
enum Event { NONE, GLINT, SHOOT }

var state := State.WAITING
var time_left: float
var _config: EnemyConfig


func _init(config: EnemyConfig) -> void:
	_config = config
	time_left = config.archer_first_shot_sec


## Advances by `delta` seconds of game time. GLINT marks the start of a
## wind-up, SHOOT the moment to loose. The scales stretch the wind-up and the
## wait between shots (statuses such as Slowed: 1.6 means 60% longer).
func tick(delta: float, can_act: bool, windup_scale := 1.0, cooldown_scale := 1.0) -> Event:
	if not can_act:
		if state == State.WINDING_UP:
			state = State.WAITING
			time_left = _config.archer_windup_sec
		return Event.NONE
	var scale := windup_scale if state == State.WINDING_UP else cooldown_scale
	time_left -= delta / maxf(scale, 0.01)
	if time_left > 0.0:
		return Event.NONE
	if state == State.WAITING:
		state = State.WINDING_UP
		time_left = _config.archer_windup_sec
		return Event.GLINT
	state = State.WAITING
	time_left = _config.archer_cooldown_sec
	return Event.SHOOT


## Pushes the next shot back (Flinching). Only delays a wait, never a wind-up in progress.
func delay(seconds: float) -> void:
	if state == State.WAITING and seconds > 0.0:
		time_left += seconds


## 0..1 progress through the current wind-up (0 when not winding up).
func windup_ratio() -> float:
	if state != State.WINDING_UP or _config.archer_windup_sec <= 0.0:
		return 0.0
	return 1.0 - clampf(time_left / _config.archer_windup_sec, 0.0, 1.0)
