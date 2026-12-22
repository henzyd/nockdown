extends GutTest
## PlayerHealth and RunnerPatrol.


func test_player_defeated_after_enough_hits() -> void:
	var player := PlayerHealth.new(3)
	watch_signals(player)
	player.take_hit(1)
	player.take_hit(1)
	assert_false(player.is_defeated())
	player.take_hit(1)
	assert_true(player.is_defeated())
	assert_signal_emit_count(player, "defeated", 1)
	player.take_hit(1)
	assert_eq(player.hits_taken, 3, "no hits counted after defeat")


func test_runner_turns_at_patrol_ends() -> void:
	var patrol := RunnerPatrol.new(1400.0, 1000.0)  # order doesn't matter
	assert_eq(patrol.step(1200.0), -1.0, "starts toward the player")
	assert_eq(patrol.step(999.0), 1.0)
	assert_eq(patrol.step(1200.0), 1.0)
	assert_eq(patrol.step(1401.0), -1.0)
