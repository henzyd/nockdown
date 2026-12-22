extends GutTest
## Plays the whole progression on paper (docs/PROGRESSION.md §10): a player who
## always buys the best value, against the real curves, prices and rewards.
## These are the pacing promises of the design; if a tuning change breaks one,
## the game stopped being fair or stopped asking for upgrades.

const LEVELS := 600

var cfg: ProgressionConfig
var base: EnemyConfig


func before_each() -> void:
	cfg = ProgressionConfig.new()
	base = Config.enemies


## Effective Power the sim player brings to a level: gear, hero and quiver, plus
## the counter bonus for carried specials (Broadhead counters archers from the
## start; every bought special adds one more match, up to the cap).
func _eff(build: PlayerBuild, matches: int) -> float:
	return PowerModel.effective_power(build.stats(), cfg, build.base_health, matches)


func _matches(build: PlayerBuild) -> int:
	var bought := build.owned_specials.size() - build.specials.free_ids().size()
	return mini(cfg.counter_cap, 1 + bought)


## Buys the best power-per-coin option while any is affordable. Returns the
## number of purchases made.
func _spend(build: PlayerBuild, reached: int) -> int:
	var bought := 0
	while true:
		var best := {}
		var best_value := 0.0
		var here := _eff(build, _matches(build))
		for slot in [Gear.Slot.BOW, Gear.Slot.HELMET, Gear.Slot.VEST]:
			var price := build.next_gear_price(slot)
			if price < 0:
				continue
			build.tiers[slot] += 1
			var gain := _eff(build, _matches(build)) - here
			build.tiers[slot] -= 1
			if gain / price > best_value:
				best_value = gain / price
				best = {"kind": "gear", "slot": slot, "price": price}
		var qp := build.next_quiver_price()
		if qp > 0:
			build.quiver_tier += 1
			var qg := _eff(build, _matches(build)) - here
			build.quiver_tier -= 1
			if qg / qp > best_value:
				best_value = qg / qp
				best = {"kind": "quiver", "price": qp}
		for hero in build.heroes.heroes:
			if build.owned_heroes.has(hero.id):
				continue
			var keep := build.hero
			build.owned_heroes.append(hero.id)
			build.hero = hero.id
			var hg := _eff(build, _matches(build)) - _eff_with(build, keep)
			build.hero = keep
			build.owned_heroes.erase(hero.id)
			if hg / hero.price > best_value:
				best_value = hg / hero.price
				best = {"kind": "hero", "id": hero.id, "price": hero.price}
		if _matches(build) < cfg.counter_cap:
			for spec in build.specials.specials:
				if build.owned_specials.has(spec.id) or reached < spec.unlock_level:
					continue
				var sg := _eff(build, _matches(build) + 1) - here
				if sg / spec.price > best_value:
					best_value = sg / spec.price
					best = {"kind": "special", "id": spec.id, "price": spec.price}
				break  # the cheapest unlocked one is the one a player buys
		if best.is_empty() or build.coins < int(best.price):
			break
		match best.kind:
			"gear":
				build.upgrade_gear(best.slot)
			"quiver":
				build.upgrade_quiver()
			"hero":
				build.buy_hero(best.id)
				_pick_best_hero(build)
			"special":
				build.buy_special(best.id, reached)
		bought += 1
	return bought


func _eff_with(build: PlayerBuild, hero: StringName) -> float:
	var keep := build.hero
	build.hero = hero
	var v := _eff(build, _matches(build))
	build.hero = keep
	return v


func _pick_best_hero(build: PlayerBuild) -> void:
	var best := build.hero
	var best_power := 0.0
	for id in build.owned_heroes:
		var p := _eff_with(build, id)
		if p > best_power:
			best_power = p
			best = id
	build.select_hero(best)


## Plays levels 1..LEVELS. `skill` scales Power: 1.0 clears a level when Power
## meets its Threat, 0.9 is a player who needs 10% more.
var debug_ratios := false


## `trajectory`, if given an Array, receives one entry per cleared level (for the design board).
func _simulate(skill: float, upgrade := true, trajectory: Variant = null) -> Dictionary:
	var build := PlayerBuild.new()
	var level := 1
	var replays := 0
	var streak := 0
	var longest := 0
	var first_buy_level := 0
	var maxed_level := 0
	var first_wall := 0
	var steps := 0
	while level <= LEVELS and steps < 20000:
		steps += 1
		if upgrade and _spend(build, level) > 0 and first_buy_level == 0:
			first_buy_level = level
		if maxed_level == 0 and build.tiers.count(30) == 3:
			maxed_level = level
		var power := _eff(build, _matches(build)) * skill
		var threat := DifficultyCurve.at(level, cfg, base).threat
		if debug_ratios and level % 25 == 0 and power >= threat:
			gut.p("level %d: power %d threat %d ratio %.2f coins %d tiers %s" % [level, roundi(power), roundi(threat), power / threat, build.coins, build.tiers])
		if first_wall == 0 and power < threat:
			first_wall = level
		var coins_mult := build.stats().coin_mult
		if power >= threat:
			if trajectory is Array:
				trajectory.append({"l": level, "power": power / skill, "tiers": build.tiers.duplicate(), "coins": build.coins,
						"hero": String(build.hero), "quiver": build.quiver_tier, "specials": build.owned_specials.size()})
			build.earn(LevelRewards.coins(level, 2, true, coins_mult, cfg))
			level += 1
			longest = maxi(longest, streak)
			streak = 0
		else:
			if not upgrade and steps > 40:
				break  # the player who never upgrades is stuck for good
			build.earn(LevelRewards.coins(maxi(1, level - 1), 2, false, coins_mult, cfg))
			replays += 1
			streak += 1
	return {"level": level - 1, "replays": replays, "longest_wait": maxi(longest, streak), "build": build,
			"first_buy_level": first_buy_level, "maxed_level": maxed_level, "first_wall": first_wall}


func test_a_player_who_never_upgrades_is_walled_before_level_twenty() -> void:
	var r := _simulate(1.0, false)
	assert_between(r.first_wall, 8, 18, "the first level that outpaces a starting build")
	assert_lt(r.level, 20, "without upgrades the climb ends early")


func test_the_first_buy_comes_within_two_levels() -> void:
	var r := _simulate(1.0)
	assert_lte(r.first_buy_level, 3, "first purchase after clearing two levels")


func test_a_strong_player_never_waits() -> void:
	var r := _simulate(1.0)
	assert_eq(r.level, LEVELS)
	assert_eq(r.replays, 0, "a player who matches the rating on every level never grinds")


func test_a_typical_player_clears_all_600_levels_with_few_waits() -> void:
	var r := _simulate(0.9)
	assert_eq(r.level, LEVELS, "never permanently stuck")
	assert_lte(r.longest_wait, 15, "no level needs more than 15 replays of coin-grinding")
	assert_lt(float(r.replays) / LEVELS, 0.15, "under 0.15 replays per level on average")
	gut.p("skill 0.9: replays=%d longest wait=%d tiers=%s coins=%d power=%d" % [
			r.replays, r.longest_wait, r.build.tiers, r.build.coins, roundi(_eff(r.build, _matches(r.build)))])


func test_a_weaker_player_still_gets_through_with_more_grinding() -> void:
	var r := _simulate(0.8)
	assert_eq(r.level, LEVELS, "even a player who needs 25% more Power than the rating finishes")
	assert_lte(r.longest_wait, 40)
	assert_gt(r.replays, _simulate(0.9).replays, "and grinds more than a typical player")


func test_there_is_always_something_to_buy() -> void:
	# Gear has master tiers 31-40, so coins keep their meaning to the end of the climb.
	var r := _simulate(0.9)
	assert_true(r.maxed_level == 0 or r.maxed_level > 450, "gear tops out (level %d) only very late" % r.maxed_level)


func test_deep_levels_still_need_heroes_and_specials() -> void:
	# Gear alone, even at tier 40, falls short of level 1000; heroes, the quiver and
	# counters are what make the late game possible. This is why they are worth buying.
	var gear_only := PlayerBuild.new()
	gear_only.tiers = [40, 40, 40]
	var deep := DifficultyCurve.at(1000, cfg, base).threat
	assert_lt(_eff(gear_only, 1), deep, "maxed gear alone cannot meet level 1000")
	var full := PlayerBuild.new()
	full.tiers = [40, 40, 40]
	full.quiver_tier = 3
	full.owned_heroes.append(&"starling")
	full.hero = &"starling"
	assert_gt(_eff(full, 3), deep, "the full build can")


func test_threat_leaves_a_margin_below_the_best_possible_build() -> void:
	var best := PlayerBuild.new()
	best.tiers = [40, 40, 40]
	best.quiver_tier = 3
	best.hero = &"starling"
	best.owned_heroes.append(&"starling")
	assert_lt(DifficultyCurve.at(600, cfg, base).threat, _eff(best, 3) * 0.8, "level 600 is beatable with room to spare")
