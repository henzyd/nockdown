extends GutTest
## FocusMeter (docs/GDD.md §3.1): slow time while drawing, drains, refills.

var _config: CombatConfig
var _meter: FocusMeter


func before_each() -> void:
	_config = CombatConfig.new()
	_config.focus_capacity_sec = 3.0
	_config.focus_time_scale = 0.3
	_config.focus_refill_delay_sec = 1.0
	_config.focus_refill_rate = 1.0
	_meter = FocusMeter.new(_config)


func test_starts_full_and_normal_speed_when_not_drawing() -> void:
	assert_eq(_meter.ratio(), 1.0)
	assert_eq(_meter.tick(0.1, false), 1.0)


func test_drawing_slows_time_and_drains() -> void:
	assert_eq(_meter.tick(1.0, true), 0.3)
	assert_almost_eq(_meter.value, 2.0, 0.0001)


func test_empty_meter_means_real_time_and_signals_once() -> void:
	watch_signals(_meter)
	_meter.tick(3.5, true)
	assert_eq(_meter.tick(0.5, true), 1.0)
	assert_signal_emit_count(_meter, "depleted", 1)


func test_refill_waits_for_the_delay() -> void:
	_meter.tick(2.0, true)  # 1.0 left
	_meter.tick(0.9, false)
	assert_almost_eq(_meter.value, 1.0, 0.0001, "no refill inside the delay")
	_meter.tick(0.5, false)
	assert_gt(_meter.value, 1.0, "refills after the delay")


func test_refill_caps_at_capacity() -> void:
	watch_signals(_meter)
	_meter.tick(1.0, true)
	for i in 50:
		_meter.tick(0.2, false)
	assert_eq(_meter.value, 3.0)
	assert_signal_emitted(_meter, "refilled")
