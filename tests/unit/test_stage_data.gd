extends GutTest
## StageData parsing: typed fields from good JSON, collected errors (never a
## crash) from bad JSON.


func test_parses_a_valid_stage() -> void:
	var stage := StageFactory.valid()
	assert_eq(stage.parse_errors.size(), 0, "\n".join(stage.parse_errors))
	assert_eq(stage.id, "test_stage")
	assert_eq(stage.fall_y, 1150.0)
	assert_eq(stage.bow, Vector2(300, 760))
	assert_eq(stage.statics.size(), 2)
	assert_eq(stage.statics[0].rect, Rect2(-200, 980, 2320, 60))
	assert_eq(stage.enemies.size(), 2)
	assert_eq(stage.enemies[1].pos, Vector2(1600, 922))
	assert_eq(stage.meta.hint, "A test")


func test_crate_defaults() -> void:
	var stage := StageFactory.valid()
	assert_eq(stage.props[0].size, StageData.DEFAULT_CRATE_SIZE)
	assert_eq(stage.props[0].hits, StageData.HITS_FROM_CONFIG, "crate hits come from config")
	assert_eq(stage.props[1].hits, 0, "iron crates never break")


func test_crate_hits_override() -> void:
	var data := StageFactory.valid_dict()
	data.props[0]["hits"] = 5
	assert_eq(StageData.from_dict(data).props[0].hits, 5)


func test_bad_values_are_reported_not_fatal() -> void:
	var data := StageFactory.valid_dict()
	data.fall_y = "low"
	data.statics[0].rect = [1, 2, 3]
	data.props[0].type = "barrel"
	data.enemies[0].pos = "here"
	data.erase("player")
	var errors := StageData.from_dict(data).parse_errors
	var text := "\n".join(errors)
	assert_string_contains(text, "fall_y")
	assert_string_contains(text, "statics[0].rect")
	assert_string_contains(text, "unknown prop 'barrel'")
	assert_string_contains(text, "enemies[0].pos")
	assert_string_contains(text, "player: expected an object")


func test_missing_file_is_reported() -> void:
	var stage := StageData.load_file("res://data/stages/does_not_exist.json")
	assert_eq(stage.parse_errors.size(), 1)
