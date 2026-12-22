extends GutTest
## Quiver and the arrowhead data (docs/GDD.md §3.4).


func _heads() -> ArrowheadSet:
	return load("res://data/config/arrowheads.tres")


func test_arrowhead_data_loads() -> void:
	var heads := _heads()
	assert_not_null(heads)
	assert_true(heads.find(&"blunt").is_unlimited(), "Blunt never runs out")
	var broad := heads.find(&"broadhead")
	assert_gt(broad.bite_multiplier, 1.0, "Broadhead bites harder")
	assert_lt(broad.mass_multiplier, 1.0, "and shoves less")
	assert_gt(broad.uses_per_stage, 0)


func test_blunt_is_always_slot_zero() -> void:
	var q := Quiver.new([&"broadhead"] as Array[StringName], _heads())
	assert_eq(q.slots[0].id, &"blunt")
	assert_eq(q.slots[1].id, &"broadhead")
	assert_eq(q.current().id, &"blunt", "starts on Blunt")


func test_unknown_and_duplicate_ids_are_skipped() -> void:
	var q := Quiver.new([&"blunt", &"nope", &"broadhead", &"broadhead"] as Array[StringName], _heads())
	assert_eq(q.slots.size(), 2)


func test_special_uses_run_out_then_fall_back() -> void:
	var q := Quiver.new([&"broadhead"] as Array[StringName], _heads())
	var uses := q.uses_left(1)
	assert_true(q.select(1))
	for i in uses:
		assert_eq(q.take().id, &"broadhead")
	assert_eq(q.uses_left(1), 0)
	assert_eq(q.current().id, &"blunt", "back to Blunt when spent")
	assert_false(q.select(1), "a spent arrowhead can't be picked")
	assert_eq(q.take().id, &"blunt")
	assert_eq(q.uses_left(0), -1)


func test_new_quiver_refills() -> void:
	var a := Quiver.new([&"broadhead"] as Array[StringName], _heads())
	a.select(1)
	a.take()
	var b := Quiver.new([&"broadhead"] as Array[StringName], _heads())
	assert_eq(b.uses_left(1), _heads().find(&"broadhead").uses_per_stage)


func test_bite_multiplies_damage() -> void:
	var cfg := EnemyConfig.new()
	var h := EnemyHealth.new(3.0)
	h.hit(HitZones.Zone.CHEST, 1000.0, cfg, 2.0)
	assert_eq(h.health, 3.0 - 2.0 * cfg.chest_multiplier)


func test_zone_hit_trick_can_name_an_arrowhead() -> void:
	var t := TrickTracker.new({"type": "zone_hit", "zone": "head", "enemy": "archer", "arrowhead": "broadhead"})
	t.enemy_hit("archer", HitZones.Zone.HEAD, false, &"blunt")
	assert_false(t.done)
	t.enemy_hit("archer", HitZones.Zone.HEAD, false, &"broadhead")
	assert_true(t.done)
