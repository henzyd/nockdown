extends GutTest
## The sound bank covers every cue the code plays; Audio throttles repeats;
## hit effects clean up after themselves.

## Cues played indirectly (a ternary, or Audio.ui_tap()).
const INDIRECT_CUES: Array[StringName] = [&"clear", &"defeat", &"ui_tap"]


func _cues_in_source() -> Array[StringName]:
	var found: Array[StringName] = []
	var regex := RegEx.create_from_string("Audio\\.play(?:_music)?(?:\\.bind)?\\(&\"([a-z_]+)\"")
	var dirs := ["res://src"]
	while not dirs.is_empty():
		var dir: String = dirs.pop_back()
		for sub in DirAccess.get_directories_at(dir):
			dirs.append(dir.path_join(sub))
		for file in DirAccess.get_files_at(dir):
			if file.ends_with(".gd"):
				for m in regex.search_all(FileAccess.get_file_as_string(dir.path_join(file))):
					found.append(StringName(m.get_string(1)))
	return found


func test_every_cue_in_the_code_has_a_sound() -> void:
	var cues := _cues_in_source()
	assert_gt(cues.size(), 10, "the scan found the cues")
	cues.append_array(INDIRECT_CUES)
	for cue in cues:
		assert_true(Audio.has_cue(cue), "no sound for cue '%s' in data/config/sounds.tres" % cue)


func test_bank_lists_jingles_and_music_that_exist() -> void:
	var bank: SoundBank = load(Audio.BANK_PATH)
	for cue in bank.jingles + bank.music:
		assert_not_null(bank.stream_for(cue), "%s has no stream" % cue)


func test_same_cue_is_throttled() -> void:
	Audio._last_played.erase(&"hit_wood")
	assert_true(Audio.play(&"hit_wood"))
	assert_false(Audio.play(&"hit_wood"), "second play in the same instant is skipped")
	# Pretend the last play was long ago (waiting frames is not wall-clock time).
	Audio._last_played[&"hit_wood"] = -1.0
	assert_true(Audio.play(&"hit_wood"), "plays again once the gap has passed")


func test_unknown_cue_is_silent() -> void:
	assert_false(Audio.play(&"no_such_cue"))


func test_effects_free_themselves() -> void:
	var parent := Node2D.new()
	add_child_autofree(parent)
	Fx.splinters(parent, Vector2(100, 100), Vector2.RIGHT)
	Fx.dust(parent, Vector2(100, 100))
	Fx.sparks(parent, Vector2(100, 100), Vector2.LEFT)
	Fx.twinkle(parent, Vector2(100, 100))
	Fx.crate_burst(parent, Vector2(100, 100))
	assert_eq(parent.get_child_count(), 6)
	await wait_seconds(1.2)
	assert_eq(parent.get_child_count(), 0, "bursts free when finished")


func test_breaking_a_crate_bursts() -> void:
	var parent := Node2D.new()
	add_child_autofree(parent)
	var crate := Crate.new(Vector2(110, 90), 2.0, 1)
	crate.gravity_scale = 0.0
	crate.position = Vector2(800, 500)
	parent.add_child(crate)
	await wait_physics_frames(2)
	var arrow := Arrow.new(1.5, 0.0)
	arrow.position = Vector2(650, 500)
	arrow.linear_velocity = Vector2(1200, 0)
	parent.add_child(arrow)
	await wait_physics_frames(20)
	assert_false(is_instance_valid(crate), "one-hit crate broke")
	var bursts := parent.get_children().filter(func(n: Node) -> bool: return n is CPUParticles2D)
	assert_gt(bursts.size(), 0, "with splinters and dirt")


func test_no_single_take_randomizer_avoids_repeats() -> void:
	# A one-take randomizer in "no repeats" mode spins forever on its second
	# play (froze the game when two figures fell in a row).
	var bank: SoundBank = load(Audio.BANK_PATH)
	for cue: StringName in bank.cues:
		var stream := bank.stream_for(cue)
		if stream is AudioStreamRandomizer:
			var r := stream as AudioStreamRandomizer
			if r.streams_count < 2:
				assert_ne(r.playback_mode, AudioStreamRandomizer.PLAYBACK_RANDOM_NO_REPEATS, "%s: one take must not use no-repeats" % cue)


func test_star_chimes_play_in_order() -> void:
	var bank: SoundBank = load(Audio.BANK_PATH)
	var star := bank.stream_for(&"star") as AudioStreamRandomizer
	assert_eq(star.playback_mode, AudioStreamRandomizer.PLAYBACK_SEQUENTIAL)


func test_knockdown_sound_can_play_twice() -> void:
	Audio._last_played.erase(&"knockdown")
	assert_true(Audio.play(&"knockdown"))
	Audio._last_played[&"knockdown"] = -1.0
	assert_true(Audio.play(&"knockdown"), "a second knockdown plays (and doesn't hang)")
