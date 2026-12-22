extends GutTest
## TrickTracker, StageResult and PlayerProgress (docs/GDD.md §3.6).


func test_multi_knock_needs_one_arrow_for_all() -> void:
	var t := TrickTracker.new({"type": "multi_knock", "count": 2})
	t.arrow_loosed()
	t.enemy_down()
	t.arrow_loosed()
	t.enemy_down()
	assert_false(t.done, "two arrows, one knockdown each")
	t.enemy_down()
	assert_true(t.done, "second knockdown for the same arrow")


func test_windup_hit() -> void:
	var t := TrickTracker.new({"type": "windup_hit"})
	t.enemy_hit("archer", HitZones.Zone.CHEST, false)
	assert_false(t.done)
	t.enemy_hit("archer", HitZones.Zone.LEGS, true)
	assert_true(t.done)


func test_zone_hit_needs_zone_and_enemy() -> void:
	var t := TrickTracker.new({"type": "zone_hit", "zone": "head", "enemy": "shield"})
	t.enemy_hit("dummy", HitZones.Zone.HEAD, false)
	t.enemy_hit("shield", HitZones.Zone.SHIELD, false)
	assert_false(t.done)
	t.enemy_hit("shield", HitZones.Zone.HEAD, false)
	assert_true(t.done)


func test_arrows_at_most() -> void:
	var t := TrickTracker.new({"type": "arrows_at_most", "count": 2})
	t.arrow_loosed()
	t.arrow_loosed()
	t.stage_cleared()
	assert_true(t.done)
	var over := TrickTracker.new({"type": "arrows_at_most", "count": 2})
	for i in 3:
		over.arrow_loosed()
	over.stage_cleared()
	assert_false(over.done)


func test_trick_spec_checks() -> void:
	assert_eq(TrickTracker.check({"type": "windup_hit", "text": "x"}).size(), 0)
	assert_string_contains("\n".join(TrickTracker.check({"type": "backflip", "text": "x"})), "unknown trick")
	assert_string_contains("\n".join(TrickTracker.check({"type": "multi_knock", "count": 0, "text": "x"})), "trick.count")
	assert_string_contains("\n".join(TrickTracker.check({"type": "zone_hit", "zone": "elbow", "text": "x"})), "trick.zone")
	assert_string_contains("\n".join(TrickTracker.check({"type": "windup_hit"})), "trick.text")


func test_stars_only_on_clear() -> void:
	assert_eq(StageResult.new("s", true, 0, true, 3).stars(), [true, true, true] as Array[bool])
	assert_eq(StageResult.new("s", true, 2, false, 3).stars(), [true, false, false] as Array[bool])
	assert_eq(StageResult.new("s", false, 0, true, 3).star_count(), 0, "a defeat earns nothing")


func test_progress_keeps_stars_across_attempts() -> void:
	var p := PlayerProgress.new()
	var first := p.record(StageResult.new("a", true, 1, true, 5))
	assert_eq(first, [true, false, true] as Array[bool])
	var second := p.record(StageResult.new("a", true, 0, false, 4))
	assert_eq(second, [false, true, false] as Array[bool], "only the new star is marked new")
	assert_eq(p.stars("a"), [true, true, true] as Array[bool])
	assert_eq(p.star_total(), 3)
	assert_eq(int(p.stages.a.best_arrows), 4)
	assert_eq(int(p.stages.a.attempts), 2)


func test_progress_round_trip_and_bad_data() -> void:
	var p := PlayerProgress.new()
	p.record(StageResult.new("a", true, 0, false, 6))
	var copy := PlayerProgress.from_dict(JSON.parse_string(JSON.stringify(p.to_dict())))
	assert_eq(copy.stars("a"), [true, true, false] as Array[bool])
	var junk := PlayerProgress.from_dict({"stages": {"x": {"stars": [true]}, "y": "nope"}})
	assert_eq(junk.stages.size(), 0, "malformed entries are skipped")
