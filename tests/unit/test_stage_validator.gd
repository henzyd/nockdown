extends GutTest
## StageValidator rules (docs/ARCHITECTURE.md §6).


func _errors_for(data: Dictionary) -> String:
	return "\n".join(StageValidator.validate(StageData.from_dict(data)))


func test_valid_stage_passes() -> void:
	assert_eq(_errors_for(StageFactory.valid_dict()), "")


func test_wrong_schema() -> void:
	var data := StageFactory.valid_dict()
	data.schema = 99
	assert_string_contains(_errors_for(data), "schema")


func test_needs_enemies_within_limit() -> void:
	var data := StageFactory.valid_dict()
	data.enemies = []
	assert_string_contains(_errors_for(data), "enemies: need 1 to")
	data.enemies = []
	for i in StageValidator.MAX_ENEMIES + 1:
		data.enemies.append({"type": "dummy", "pos": [800 + i * 100, 300]})
	assert_string_contains(_errors_for(data), "enemies: need 1 to")


func test_bow_must_be_in_left_third() -> void:
	var data := StageFactory.valid_dict()
	data.player.bow = [900, 760]
	assert_string_contains(_errors_for(data), "player.bow")


func test_enemy_too_close_to_bow() -> void:
	var data := StageFactory.valid_dict()
	data.enemies[1].pos = [450, 700]
	assert_string_contains(_errors_for(data), "right of the bow")


func test_off_screen_body() -> void:
	var data := StageFactory.valid_dict()
	data.props[0].pos = [2100, 935]
	assert_string_contains(_errors_for(data), "props[0].pos")


func test_crate_hits_must_be_positive() -> void:
	var data := StageFactory.valid_dict()
	data.props[0]["hits"] = 0
	assert_string_contains(_errors_for(data), "iron_crate")


func test_body_overlapping_a_surface() -> void:
	var data := StageFactory.valid_dict()
	data.props[0].pos = [1180, 960]  # sinks into the tabletop
	assert_string_contains(_errors_for(data), "props[0] overlaps statics[0]")


func test_bodies_overlapping_each_other() -> void:
	var data := StageFactory.valid_dict()
	data.enemies[0].pos = [1180, 900]  # inside the crate
	assert_string_contains(_errors_for(data), "props[0] overlaps enemies[0]")


func test_touching_is_allowed() -> void:
	# The crate's bottom edge sits exactly on the tabletop; the enemy stands on the crate.
	var stage := StageFactory.valid()
	var crate := StageValidator.body_rect(stage.props[0])
	assert_eq(crate.end.y, 980.0)
	assert_eq(StageValidator.validate(stage).size(), 0)


func test_trick_must_be_known() -> void:
	var data := StageFactory.valid_dict()
	data.trick = {"type": "backflip", "text": "x"}
	assert_string_contains(_errors_for(data), "unknown trick")


func test_trick_must_fit_the_stage() -> void:
	var data := StageFactory.valid_dict()
	data.trick = {"type": "windup_hit", "text": "x"}
	assert_string_contains(_errors_for(data), "needs an archer")
	data.trick = {"type": "zone_hit", "zone": "legs", "enemy": "runner", "text": "x"}
	assert_string_contains(_errors_for(data), "no 'runner'")
	data.trick = {"type": "multi_knock", "count": 3, "text": "x"}
	assert_string_contains(_errors_for(data), "more than the stage's enemies")


func test_trick_is_required() -> void:
	var data := StageFactory.valid_dict()
	data.erase("trick")
	assert_string_contains(_errors_for(data), "trick: expected an object")


func test_arrowheads_must_be_known() -> void:
	var data := StageFactory.valid_dict()
	data["arrowheads"] = ["blunt", "laser"]
	assert_string_contains(_errors_for(data), "unknown arrowhead 'laser'")


func test_trick_arrowhead_must_be_carried() -> void:
	var data := StageFactory.valid_dict()
	data["arrowheads"] = ["blunt"]
	data.enemies[0].type = "dummy"
	data.trick = {"type": "zone_hit", "zone": "head", "arrowhead": "broadhead", "text": "x"}
	assert_string_contains(_errors_for(data), "isn't carried")


func test_archer_must_be_in_range() -> void:
	var data := StageFactory.valid_dict()
	data.enemies[1] = {"type": "archer", "pos": [1900, 924]}
	data.props.remove_at(1)  # make room
	assert_string_contains(_errors_for(data), "too far for its arrows")
	data.enemies[1] = {"type": "archer", "pos": [1500, 924]}
	assert_eq(_errors_for(data), "")
