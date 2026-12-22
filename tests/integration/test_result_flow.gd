extends GutTest
## The stage's end: result recorded, panel shown with the right stars and
## buttons. (Buttons aren't pressed: that reloads the running scene.)

const STAGE := preload("res://src/gameplay/stage.tscn")


func _play(stage_id: String) -> Node2D:
	var scene: Node2D = STAGE.instantiate()
	scene.stage_id = stage_id
	add_child_autofree(scene)
	await wait_physics_frames(2)
	return scene


func test_clear_shows_stars_and_next() -> void:
	var scene := await _play("w01_s001")
	for enemy: PegEnemy in scene.enemies:
		enemy._go_down()
	assert_eq(scene.outcome, scene.Outcome.CLEARED)
	assert_eq(scene.result.stars(), [true, true, true] as Array[bool], "no arrows, no hits: trick (<= 4 arrows) too")
	await wait_seconds(scene.RESULT_DELAY_SEC + 0.2)
	var panel: ResultPanel = scene.result_panel
	assert_not_null(panel)
	assert_eq(panel.stars.size(), 3)
	assert_not_null(panel.find_child("NextButton", true, false))
	assert_true(SaveService.progress.is_cleared("w01_s001"))


func test_defeat_shows_retry_only() -> void:
	var scene := await _play("w01_s002")
	for i in scene.player.max_health:
		scene.player.take_hit(1)
	await wait_seconds(scene.RESULT_DELAY_SEC + 0.2)
	var panel: ResultPanel = scene.result_panel
	assert_not_null(panel)
	assert_eq(panel.stars.size(), 0, "no stars on defeat")
	assert_null(panel.find_child("NextButton", true, false))
	assert_not_null(panel.find_child("RetryButton", true, false))


func test_next_level_continues_into_generated_levels() -> void:
	var ids := StageCatalog.stage_ids()
	var first := await _play(ids[0])
	assert_eq(first.next_stage_id(), ids[1], "level 2 follows level 1")
	var last := await _play(ids[ids.size() - 1])
	assert_eq(last.next_stage_id(), LevelGenerator.id_for(ids.size() + 1), "after the hand-made levels the game never wraps: it generates")


func test_arrowhead_bar_follows_the_stage_loadout() -> void:
	var blunt_only := await _play("w01_s001")
	assert_false(blunt_only.arrowhead_bar.visible, "no selector when only Blunt is carried")
	var with_special := await _play("w01_s005")
	assert_true(with_special.arrowhead_bar.visible)
	assert_eq(with_special.quiver.slots.size(), 2)
	assert_not_null(with_special.arrowhead_bar.find_child("Slot_broadhead", true, false))


func test_a_draw_can_start_next_to_the_archer() -> void:
	# Regression: touches in the left third used to be ignored.
	var scene := await _play("w01_s002")
	var press := InputEventScreenTouch.new()
	press.pressed = true
	press.position = scene.stage.bow + Vector2(-60, 20)
	scene._unhandled_input(press)
	assert_true(scene._drawing, "pressing beside the archer starts a draw")
	var drag := InputEventScreenDrag.new()
	drag.position = press.position + Vector2(-400, 120)
	scene._unhandled_input(drag)
	var release := InputEventScreenTouch.new()
	release.pressed = false
	release.position = drag.position
	scene._unhandled_input(release)
	assert_eq(scene._arrows_loosed, 1, "and releasing looses an arrow")
