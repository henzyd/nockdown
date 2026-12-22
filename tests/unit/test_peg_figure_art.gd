extends GutTest
## The peg-figure part sprites and the PegFigureArt node that stacks them.

const FIGURES := ["player", "dummy", "archer", "shield", "runner"]
const EXTRAS := {
	"player": ["quiver", "arm_bow", "arm_bow_drawn", "hat"],
	"dummy": [],
	"archer": ["cape", "arm_bow", "arm_bow_drawn", "hat"],
	"shield": ["shield", "hat"],
	"runner": ["hat"],
}


func _expected_parts(figure: String) -> Array:
	var parts: Array = ["legs" if figure == "runner" else "base", "body"]
	for eyes in ["dots", "sleepy", "spiral", "x"]:
		parts.append("head_" + eyes)
	parts.append_array(EXTRAS[figure])
	return parts


func test_every_part_file_exists_and_loads() -> void:
	for figure in FIGURES:
		for part in _expected_parts(figure):
			var path := PegFigureArt.PART_PATH % [figure, part]
			assert_true(ResourceLoader.exists(path), "%s is imported" % path)
			assert_true(load(path) is Texture2D, "%s loads as a Texture2D" % path)


func test_parts_of_a_figure_share_one_size_at_2x() -> void:
	for figure in FIGURES:
		var size := Vector2.ZERO
		for part in _expected_parts(figure):
			var texture := load(PegFigureArt.PART_PATH % [figure, part]) as Texture2D
			if size == Vector2.ZERO:
				size = texture.get_size()
			assert_eq(texture.get_size(), size, "%s/%s matches its siblings" % [figure, part])
		assert_eq(size, Vector2(224, 308), "%s is 112x154 art units at 2x" % figure)


func test_each_kind_builds_its_layers_in_order() -> void:
	var expected := {
		"player": ["quiver", "base", "body", "head", "hat", "arm_bow"],
		"dummy": ["base", "body", "head"],
		"archer": ["cape", "base", "body", "head", "hat", "arm_bow"],
		"shield": ["base", "body", "head", "hat", "shield"],
		"runner": ["legs", "body", "head", "hat"],
	}
	for figure in FIGURES:
		var art := PegFigureArt.new(figure)
		add_child_autofree(art)
		assert_eq(Array(art.layer_names()), expected[figure], "%s layers" % figure)
		for part in expected[figure]:
			assert_not_null(art.layer(part).texture, "%s/%s has a texture" % [figure, part])
			assert_eq(art.layer(part).scale, Vector2(0.5, 0.5), "sprites draw at half the 2x import")


func test_enemies_build_art_for_their_kind() -> void:
	var config := EnemyConfig.new()
	var enemies: Array[PegEnemy] = [
		PegEnemy.new(1200.0, 3.0, config),
		ArcherEnemy.new(1200.0, config, Vector2.ZERO),
		ShieldEnemy.new(1200.0, config),
		RunnerEnemy.new(1200.0, config, 0.0, 100.0),
	]
	var kinds := ["dummy", "archer", "shield", "runner"]
	for i in enemies.size():
		add_child_autofree(enemies[i])
		assert_eq(enemies[i].art.kind, kinds[i])
		assert_eq(enemies[i].art.position, Vector2(0, PegEnemy.HEIGHT / 2.0), "base sits on the capsule bottom")


func test_eyes_flash_windup_and_down() -> void:
	var art := PegFigureArt.new("archer")
	add_child_autofree(art)
	assert_eq(art.eyes, &"dots")
	art.set_eyes(&"spiral")
	assert_eq(art.layer("head").texture, load(PegFigureArt.PART_PATH % ["archer", "head_spiral"]))
	art.set_flash(true)
	assert_eq(art.modulate, PegFigureArt.FLASH_PALE)
	art.set_flash(false)
	assert_eq(art.modulate, Color.WHITE)
	art.set_windup(0.5)
	assert_eq(art.layer("arm_bow").texture, load(PegFigureArt.PART_PATH % ["archer", "arm_bow_drawn"]))
	art.set_windup(0.0)
	assert_eq(art.layer("arm_bow").texture, load(PegFigureArt.PART_PATH % ["archer", "arm_bow"]))
	art.set_windup(1.0)
	art.set_down()
	assert_eq(art.eyes, &"x")
	assert_eq(art.windup, 0.0, "down cancels the wind-up")
	assert_eq(art.layer("arm_bow").texture, load(PegFigureArt.PART_PATH % ["archer", "arm_bow"]))


func test_dummy_wears_sleepy_eyes_normally() -> void:
	var art := PegFigureArt.new("dummy")
	add_child_autofree(art)
	assert_eq(art.eyes, &"sleepy")
	assert_eq(art.normal_eyes(), &"sleepy")


func test_enemy_goes_down_with_x_eyes() -> void:
	var stage := Node2D.new()  # the dust puff is added to the enemy's parent
	add_child_autofree(stage)
	var enemy := ShieldEnemy.new(1200.0, EnemyConfig.new())
	stage.add_child(enemy)
	enemy._go_down()
	assert_eq(enemy.art.eyes, &"x")
	assert_almost_eq(enemy.modulate.a, 0.55, 0.001)
