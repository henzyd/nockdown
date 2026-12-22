class_name StatusEffects
extends RefCounted
## The statuses on one enemy and what they do to it (docs/ARROWHEADS.md,
## Statuses). Pure rules: the PegEnemy node asks it whether it may shoot or
## walk, how its timers stretch, and what to draw.
##
## Timed statuses count down; a second hit refreshes the time to the longer
## of the two (no stacking). `REST_OF_STAGE` statuses never expire. Inked
## counts wild shots instead of seconds; Flinching adds delay once per hit.

signal changed

const REST_OF_STAGE := -1.0
const IDS: PackedStringArray = ["slowed", "stunned", "pinned", "chipped", "held", "flinch",
	"tickled", "inked", "lifted", "tangled", "disarmed", "squashed"]

var config: StatusConfig
## status id -> seconds left (REST_OF_STAGE for permanent ones)
var _left := {}
var _wild_shots := 0
var _pending_delay := 0.0


func _init(p_config: StatusConfig) -> void:
	config = p_config


## Applies a status for `seconds` (0 or less with no duration means rest of stage).
func apply(id: StringName, seconds: float) -> void:
	if not IDS.has(id):
		push_warning("Unknown status '%s'" % id)
		return
	match id:
		&"inked":
			_wild_shots = config.inked_shots
			_left[id] = REST_OF_STAGE
		&"flinch":
			_pending_delay += config.flinch_delay_sec
			_left[id] = maxf(float(_left.get(id, 0.0)), 1.0)  # shown briefly
		&"disarmed":
			_left[id] = REST_OF_STAGE
		_:
			var old := float(_left.get(id, 0.0))
			_left[id] = REST_OF_STAGE if old == REST_OF_STAGE else maxf(old, seconds)
	changed.emit()


func tick(delta: float) -> void:
	var expired := false
	for id: StringName in _left.keys():
		var left := float(_left[id])
		if left == REST_OF_STAGE:
			continue
		left -= delta
		if left <= 0.0:
			_left.erase(id)
			expired = true
		else:
			_left[id] = left
	if expired:
		changed.emit()


func has(id: StringName) -> bool:
	return _left.has(id)


func seconds_left(id: StringName) -> float:
	return float(_left.get(id, 0.0))


func active() -> PackedStringArray:
	var out := PackedStringArray()
	for id in IDS:
		if _left.has(id):
			out.append(id)
	return out


## Shooting and wind-ups are blocked.
func blocks_shooting() -> bool:
	return has(&"stunned") or has(&"pinned") or has(&"tickled") or has(&"lifted")


## Walking is blocked.
func blocks_walking() -> bool:
	return blocks_shooting() or has(&"held") or has(&"tangled")


## How much longer a wind-up takes (1 = normal).
func windup_scale() -> float:
	var s := 1.0
	if has(&"slowed"):
		s *= config.slowed_time_scale
	if has(&"squashed"):
		s *= config.squashed_windup_scale
	return s


## How much longer the wait between shots takes (1 = normal).
func cooldown_scale() -> float:
	return config.slowed_time_scale if has(&"slowed") else 1.0


func walk_scale() -> float:
	var s := 1.0
	if has(&"slowed"):
		s *= config.slowed_walk
	if has(&"squashed"):
		s *= config.squashed_walk
	return s


func damage_taken_scale() -> float:
	return config.chipped_damage_taken if has(&"chipped") else 1.0


## Delay to add to the next shot (from flinches); reading it clears it.
func take_shot_delay() -> float:
	var d := _pending_delay
	_pending_delay = 0.0
	return d


## Call when the enemy shoots: true if this shot flies wild (and uses one up).
func take_wild_shot() -> bool:
	if _wild_shots <= 0:
		return false
	_wild_shots -= 1
	if _wild_shots == 0:
		_left.erase(&"inked")
		changed.emit()
	return true


func height_scale() -> float:
	return config.squashed_height if has(&"squashed") else 1.0
