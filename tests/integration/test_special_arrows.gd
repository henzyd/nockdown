extends GutTest
## Every special arrowhead does what docs/ARROWHEADS.md says, in real physics.

const FLOOR_TOP := 980.0
const STAND_Y := FLOOR_TOP - PegEnemy.HEIGHT / 2.0 - 1.0
const BOW := Vector2(300, 760)

var root: Node2D
var heads: ArrowheadSet
var config: EnemyConfig


func before_each() -> void:
	root = Node2D.new()
	add_child_autofree(root)
	root.add_child(Surface.new("tabletop", Rect2(-400, FLOOR_TOP, 3000, 60)))
	heads = load("res://data/config/arrowheads.tres")
	config = EnemyConfig.new()


func _fire(id: StringName, from: Vector2, velocity: Vector2, gravity := 0.0) -> Arrow:
	var arrow := Arrow.new(1.5, gravity)
	arrow.set_arrowhead(heads.find(id))
	root.add_child(arrow)
	arrow.launch(from, velocity / heads.find(id).speed_multiplier)  # exact speed for the test
	arrow.origin = BOW
	return arrow


func _dummy(x: float, y := STAND_Y) -> PegEnemy:
	var e := PegEnemy.new(1150.0, 3.0, config)
	e.position = Vector2(x, y)
	root.add_child(e)
	return e


func test_data_is_complete() -> void:
	assert_eq(heads.arrowheads.size(), 16, "Blunt and 15 specials")
	var behaviours := [&"", &"hook", &"split", &"bounce", &"pin", &"cut", &"pierce", &"lift", &"wrap", &"magnet", &"burst", &"heavy"]
	var free := 0
	for spec in heads.arrowheads:
		assert_true(behaviours.has(spec.behaviour), "%s: known behaviour" % spec.id)
		for status in spec.statuses:
			assert_true(StatusEffects.IDS.has(status), "%s: known status %s" % [spec.id, status])
		if spec.id != &"blunt" and spec.price_coins == 0:
			free += 1
	assert_eq(free, 3, "three free specials")


func test_broadhead_chips() -> void:
	var e := _dummy(800)
	await wait_physics_frames(3)
	_fire(&"broadhead", Vector2(600, STAND_Y), Vector2(1200, 0))
	await wait_physics_frames(10)
	assert_true(e.statuses.has(&"chipped"))
	assert_eq(e.statuses.damage_taken_scale(), Config.statuses.chipped_damage_taken)


func test_tack_pins_then_slows() -> void:
	var e := _dummy(800)
	await wait_physics_frames(3)
	_fire(&"tack", Vector2(600, STAND_Y), Vector2(1200, 0))
	await wait_physics_frames(10)
	assert_true(e.statuses.has(&"pinned"))
	assert_true(e.freeze, "held fast")
	assert_false(e.can_act())
	e.statuses.tick(4.1)
	await wait_physics_frames(2)
	assert_false(e.freeze, "works loose after 4 s")
	assert_true(e.statuses.has(&"slowed"), "still slowed after the pin")


func test_hook_line_pulls_toward_you() -> void:
	var e := _dummy(900)
	await wait_physics_frames(3)
	_fire(&"hook_line", Vector2(700, STAND_Y - 20), Vector2(1200, 0))
	await wait_physics_frames(20)
	assert_lt(e.position.x, 900.0, "yanked toward the bow")
	assert_true(e.statuses.has(&"held"))


func test_splitter_makes_three() -> void:
	_fire(&"splitter", Vector2(400, 700), Vector2(500, -500), 1.0)
	await wait_physics_frames(40)
	var arrows := root.get_children().filter(func(n: Node) -> bool: return n is Arrow)
	assert_eq(arrows.size(), 3, "splits at the top of its arc")


func test_spring_bounces_once() -> void:
	var a := _fire(&"spring", Vector2(400, 900), Vector2(300, 600), 1.0)
	await wait_physics_frames(14)
	assert_lt(a.linear_velocity.y, 0.0, "heading up again after the floor")
	assert_false(a.spent, "a bounce doesn't use it up")


func test_drill_bores_through_a_crate() -> void:
	var crate := Crate.new(Vector2(60, 200), 50.0, 3)
	crate.position = Vector2(800, FLOOR_TOP - 100)
	root.add_child(crate)
	await wait_physics_frames(3)
	var a := _fire(&"drill", Vector2(600, FLOOR_TOP - 100), Vector2(1400, 0))
	await wait_physics_frames(20)
	assert_gt(a.global_position.x, 860.0, "out the other side")


func test_saw_breaks_a_crate_in_one_hit() -> void:
	var crate := Crate.new(Vector2(110, 90), 2.0, 3)
	crate.position = Vector2(800, FLOOR_TOP - 46)
	root.add_child(crate)
	await wait_physics_frames(3)
	_fire(&"saw", Vector2(600, FLOOR_TOP - 46), Vector2(1200, 0))
	await wait_physics_frames(10)
	assert_false(is_instance_valid(crate), "cut through")


func test_anchor_crushes_through_a_crate() -> void:
	var crate := Crate.new(Vector2(110, 90), 2.0, 3)
	crate.position = Vector2(800, FLOOR_TOP - 46)
	root.add_child(crate)
	await wait_physics_frames(3)
	_fire(&"anchor", Vector2(800, 600), Vector2(0, 900))
	await wait_physics_frames(30)  # ~290 px to fall at 900 px/s
	assert_false(is_instance_valid(crate), "crushed")


func test_magnet_tears_the_shield_away() -> void:
	var s := ShieldEnemy.new(1150.0, config)
	s.position = Vector2(800, STAND_Y)
	root.add_child(s)
	await wait_physics_frames(3)
	_fire(&"magnet", Vector2(600, STAND_Y), Vector2(1200, 0))
	await wait_physics_frames(10)
	assert_false(s.has_shield)
	assert_true(s.statuses.has(&"disarmed"))
	var loose := root.get_children().filter(func(n: Node) -> bool: return n is LooseShield)
	assert_eq(loose.size(), 1, "the shield flies off")


func test_popper_shoves_and_startles_without_damage() -> void:
	var near := _dummy(860)
	var far := _dummy(1300)
	await wait_physics_frames(3)
	_fire(&"popper", Vector2(600, STAND_Y - 30), Vector2(1200, 0))
	await wait_physics_frames(12)
	assert_true(near.statuses.has(&"slowed"), "startled in the ring")
	assert_false(far.statuses.has(&"slowed"), "out of the ring")
	assert_eq(near.health.health, near.health.max_health, "no damage")


func test_balloon_lifts() -> void:
	var e := _dummy(800)
	await wait_physics_frames(3)
	_fire(&"balloon", Vector2(600, STAND_Y), Vector2(1200, 0))
	await wait_physics_frames(60)
	assert_true(e.statuses.has(&"lifted"))
	assert_lt(e.position.y, STAND_Y - 10.0, "floating up")
	assert_false(e.can_act())


func test_bolas_tangles() -> void:
	var e := _dummy(800)
	await wait_physics_frames(3)
	_fire(&"bolas", Vector2(600, STAND_Y + 40), Vector2(1200, 0))
	await wait_physics_frames(10)
	assert_true(e.statuses.has(&"tangled"))
	assert_true(e.statuses.blocks_walking())


func test_ink_makes_shots_wild() -> void:
	var e := _dummy(800)
	await wait_physics_frames(3)
	_fire(&"ink", Vector2(600, STAND_Y - 40), Vector2(1200, 0))
	await wait_physics_frames(10)
	assert_true(e.statuses.take_wild_shot())
	assert_true(e.statuses.take_wild_shot())
	assert_false(e.statuses.take_wild_shot())


func test_feather_floats_with_a_full_preview() -> void:
	var f := heads.find(&"feather")
	assert_true(f.preview_full)
	assert_lt(f.gravity_multiplier, 1.0)
	var full := ShotModel.preview_points(Vector2.ZERO, Vector2(500, -500), 980.0, Config.combat, true)
	var normal := ShotModel.preview_points(Vector2.ZERO, Vector2(500, -500), 980.0, Config.combat)
	assert_gt(full.size(), normal.size())


func test_tickled_archer_holds_fire() -> void:
	config.archer_first_shot_sec = 0.1
	var a := ArcherEnemy.new(1150.0, config, Vector2(270, 760))
	a.position = Vector2(1200, STAND_Y)
	root.add_child(a)
	await wait_physics_frames(2)
	a.add_status(&"tickled", 3.0)
	await wait_physics_frames(90)
	var arrows := root.get_children().filter(func(n: Node) -> bool: return n is Arrow)
	assert_eq(arrows.size(), 0, "laughing too hard to shoot")


func test_stage_quiver_uses_the_equipped_specials() -> void:
	# A stage whose file lists no arrowheads carries what the player has equipped.
	var ids := StageCatalog.stage_ids()
	var open_id := ""
	for id in ids:
		if StageCatalog.load_stage(id).arrowheads.is_empty():
			open_id = id
			break
	if open_id.is_empty():
		pass_test("every stage names its own heads")
		return
	var build := SaveService.progress.build
	var scene: Node2D = load("res://src/gameplay/stage.tscn").instantiate()
	scene.stage_id = open_id
	add_child_autofree(scene)
	await wait_physics_frames(2)
	var carried: Array[StringName] = []
	for spec in scene.quiver.slots:
		carried.append(spec.id)
	assert_eq(carried[0], &"blunt")
	for id in build.equipped:
		assert_true(carried.has(id), "%s equipped and carried" % id)
