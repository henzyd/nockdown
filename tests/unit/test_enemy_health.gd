extends GutTest
## HitZones and EnemyHealth (docs/GDD.md §3.2).

var config: EnemyConfig


func before_each() -> void:
	config = EnemyConfig.new()


func test_zones_from_hit_point() -> void:
	assert_eq(HitZones.zone_for(Vector2(0, -40), false), HitZones.Zone.HEAD)
	assert_eq(HitZones.zone_for(Vector2(-20, 0), false), HitZones.Zone.CHEST)
	assert_eq(HitZones.zone_for(Vector2(0, 45), false), HitZones.Zone.LEGS)


func test_shield_covers_front_but_not_head() -> void:
	assert_eq(HitZones.zone_for(Vector2(-24, 0), true), HitZones.Zone.SHIELD)
	assert_eq(HitZones.zone_for(Vector2(-24, 40), true), HitZones.Zone.SHIELD)
	assert_eq(HitZones.zone_for(Vector2(-24, -40), true), HitZones.Zone.HEAD, "lob over the shield")
	assert_eq(HitZones.zone_for(Vector2(20, 0), true), HitZones.Zone.CHEST, "back is open")


func test_head_hits_hardest() -> void:
	var head := EnemyHealth.new(3.0)
	var chest := EnemyHealth.new(3.0)
	head.hit(HitZones.Zone.HEAD, 1000.0, config)
	chest.hit(HitZones.Zone.CHEST, 1000.0, config)
	assert_lt(head.health, chest.health)


func test_two_head_hits_defeat_a_three_health_enemy() -> void:
	var health := EnemyHealth.new(3.0)
	health.hit(HitZones.Zone.HEAD, 1000.0, config)
	assert_false(health.is_defeated())
	health.hit(HitZones.Zone.HEAD, 1000.0, config)
	assert_true(health.is_defeated())


func test_shield_blocks_damage() -> void:
	var health := EnemyHealth.new(3.0)
	assert_eq(health.hit(HitZones.Zone.SHIELD, 1000.0, config), 0.0)
	assert_eq(health.health, 3.0)


func test_leg_hit_stuns_then_wears_off() -> void:
	var health := EnemyHealth.new(3.0)
	health.hit(HitZones.Zone.LEGS, 1000.0, config)
	assert_true(health.is_stunned())
	health.tick(config.legs_stun_sec + 0.01)
	assert_false(health.is_stunned())


func test_slow_arrows_deal_no_damage() -> void:
	var health := EnemyHealth.new(3.0)
	assert_eq(health.hit(HitZones.Zone.HEAD, config.min_damage_speed - 1.0, config), 0.0)
	assert_eq(health.health, 3.0)
