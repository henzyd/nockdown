class_name FocusMeter
extends RefCounted
## Focus draw (docs/GDD.md §3.1): while the bow is drawn and focus remains,
## the world runs slow. Driven with REAL (unscaled) seconds.

signal depleted
signal refilled

var config: CombatConfig
var value: float  # seconds of focus left
var _since_release: float = INF
var _was_empty: bool = false


func _init(p_config: CombatConfig) -> void:
	config = p_config
	value = config.focus_capacity_sec


## Advance by `real_delta` seconds. Returns the world time scale to apply.
func tick(real_delta: float, drawing: bool) -> float:
	if drawing:
		_since_release = 0.0
		if value > 0.0:
			value = maxf(0.0, value - real_delta)
			if value == 0.0 and not _was_empty:
				_was_empty = true
				depleted.emit()
			return config.focus_time_scale if value > 0.0 else 1.0
		return 1.0
	_since_release += real_delta
	if _since_release >= config.focus_refill_delay_sec and value < config.focus_capacity_sec:
		value = minf(config.focus_capacity_sec, value + config.focus_refill_rate * real_delta)
		if value == config.focus_capacity_sec:
			_was_empty = false
			refilled.emit()
	return 1.0


func ratio() -> float:
	return value / config.focus_capacity_sec
