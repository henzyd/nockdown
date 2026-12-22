extends GutTest
## ShotModel (docs/GDD.md §3.1): drag -> velocity, power curve, preview arc.

const W := 1920.0

var _config: CombatConfig


func before_each() -> void:
	_config = CombatConfig.new()


func test_combat_config_file_loads() -> void:
	var config := load("res://data/config/combat.tres") as CombatConfig
	assert_not_null(config, "combat.tres loads as CombatConfig")


func test_tiny_drag_is_no_shot() -> void:
	assert_eq(ShotModel.launch_velocity(Vector2(-5, 5), W, _config), Vector2.ZERO)


func test_drag_back_shoots_forward() -> void:
	var v := ShotModel.launch_velocity(Vector2(-200, 100), W, _config)
	assert_gt(v.x, 0.0, "dragging left shoots right")
	assert_lt(v.y, 0.0, "dragging down shoots up")
	assert_almost_eq(v.normalized(), -Vector2(-200, 100).normalized(), Vector2(0.001, 0.001))


func test_power_grows_with_drag_and_caps_at_full_power_length() -> void:
	var full_px := W * _config.full_power_drag_ratio
	var soft := ShotModel.launch_velocity(Vector2(-full_px * 0.3, 0), W, _config).length()
	var firm := ShotModel.launch_velocity(Vector2(-full_px * 0.7, 0), W, _config).length()
	var full := ShotModel.launch_velocity(Vector2(-full_px, 0), W, _config).length()
	var over := ShotModel.launch_velocity(Vector2(-full_px * 2.0, 0), W, _config).length()
	assert_lt(soft, firm)
	assert_lt(firm, full)
	assert_almost_eq(full, _config.max_speed, 0.01)
	assert_almost_eq(over, _config.max_speed, 0.01, "no extra power past full draw")


func test_soft_shots_are_real_soft_shots() -> void:
	# Unlike the reference game, a half draw must not already be near full power.
	var full_px := W * _config.full_power_drag_ratio
	var half := ShotModel.power_ratio(Vector2(-full_px * 0.5, 0), W, _config)
	assert_lt(half, 0.6)


func test_preview_shows_only_a_fraction_of_the_flight() -> void:
	var v := Vector2(1000, -600)
	var pts := ShotModel.preview_points(Vector2.ZERO, v, 980.0, _config)
	assert_eq(pts.size(), _config.preview_dots)
	var end_t := _config.preview_flight_sec * _config.preview_fraction
	assert_almost_eq(pts[pts.size() - 1], ShotModel.position_at(Vector2.ZERO, v, 980.0, end_t), Vector2(0.01, 0.01))


func test_arc_falls_under_gravity() -> void:
	var p1 := ShotModel.position_at(Vector2.ZERO, Vector2(500, 0), 980.0, 1.0)
	assert_almost_eq(p1, Vector2(500, 490), Vector2(0.01, 0.01))


func test_solve_launch_hits_the_target() -> void:
	var origin := Vector2(1500, 700)
	var target := Vector2(300, 760)
	var g := 980.0
	for high in [false, true]:
		var v := ShotModel.solve_launch(origin, target, 1150.0, g, high)
		assert_ne(v, Vector2.ZERO)
		assert_almost_eq(v.length(), 1150.0, 0.5)
		var t := (target.x - origin.x) / v.x
		var landed := ShotModel.position_at(origin, v, g, t)
		assert_almost_eq(landed.y, target.y, 1.0, "arc high=%s lands on target" % high)


func test_solve_launch_out_of_reach() -> void:
	assert_eq(ShotModel.solve_launch(Vector2.ZERO, Vector2(-5000, 0), 300.0, 980.0), Vector2.ZERO)
