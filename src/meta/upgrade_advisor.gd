class_name UpgradeAdvisor
extends RefCounted
## Ranks what the player could buy by Power gained on a level per coin
## (docs/PROGRESSION.md §9). Shows the way to the next upgrade without ever
## locking a level.


## Up to `count` options, best value first. Each is
## { "kind", "id", "label", "price", "gain", "affordable" }; options that add
## no Power on this level are dropped.
static func top(build: PlayerBuild, difficulty: LevelDifficulty, tags: PackedStringArray,
		reached_level: int, count := 3) -> Array[Dictionary]:
	var base := _score(build, tags)
	var options: Array[Dictionary] = []
	for slot in [Gear.Slot.BOW, Gear.Slot.HELMET, Gear.Slot.VEST]:
		var price := build.next_gear_price(slot)
		if price > 0:
			var copy := _copy(build)
			copy.tiers[slot] += 1
			options.append(_option("gear", str(slot), "%s tier %d" % [Gear.slot_name(slot), build.tiers[slot] + 1], price, build, copy, tags, base))
	var quiver_price := build.next_quiver_price()
	if quiver_price > 0:
		var q := _copy(build)
		q.quiver_tier += 1
		options.append(_option("quiver", "quiver", "Quiver tier %d" % (build.quiver_tier + 1), quiver_price, build, q, tags, base))
	for hero in build.heroes.heroes:
		if not build.owned_heroes.has(hero.id) and hero.price > 0:
			var h := _copy(build)
			h.owned_heroes.append(hero.id)
			h.hero = hero.id
			options.append(_option("hero", str(hero.id), "Hero %s" % hero.display_name, hero.price, build, h, tags, base))
	for spec in build.specials.specials:
		if build.owned_specials.has(spec.id) or reached_level < spec.unlock_level:
			continue
		var counters_level := false
		for tag in spec.counters:
			counters_level = counters_level or tags.has(tag)
		if not counters_level:
			continue
		var sp := _copy(build)
		sp.owned_specials.append(spec.id)
		if sp.equipped.size() >= ArrowheadSet.MAX_SPECIALS:
			sp.equipped.remove_at(0)
		sp.equipped.append(spec.id)
		options.append(_option("special", str(spec.id), "%s arrow" % str(spec.id).capitalize().replace("_", "-"), spec.price, build, sp, tags, base))
	var useful := options.filter(func(o: Dictionary) -> bool: return float(o.gain) > 0.0)
	useful.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return float(a.gain) / maxf(1.0, float(a.price)) > float(b.gain) / maxf(1.0, float(b.price)))
	var out: Array[Dictionary] = []
	for o in useful.slice(0, count):
		out.append(o)
	return out


## One line for the defeat panel; empty when nothing helps or the level is not hard.
static func hint(build: PlayerBuild, difficulty: LevelDifficulty, tags: PackedStringArray, reached_level: int) -> String:
	var rating := PowerModel.rate(build, difficulty, tags)
	if rating.rating == PowerModel.Rating.EASY or rating.rating == PowerModel.Rating.FAIR:
		return ""
	var best := top(build, difficulty, tags, reached_level, 1)
	if best.is_empty():
		return ""
	var o := best[0]
	var line := "This level is %s for your build. Best next buy: %s (+%.0f Power, %d coins)" % [
			PowerModel.label(rating.rating), o.label, float(o.gain), int(o.price)]
	if not bool(o.affordable):
		line += ", %d more to go" % (int(o.price) - build.coins)
	return line


static func _score(build: PlayerBuild, tags: PackedStringArray) -> float:
	var matching := build.specials.matches(build.equipped, tags)
	return PowerModel.effective_power(build.stats(), build.config, build.base_health, matching)


static func _copy(build: PlayerBuild) -> PlayerBuild:
	var copy := PlayerBuild.from_dict(build.to_dict(), build.config, build.heroes, build.specials)
	# from_dict drops specials that aren't owned yet; tiers and heroes are copied as-is.
	return copy


static func _option(kind: String, id: String, label: String, price: int, build: PlayerBuild,
		after: PlayerBuild, tags: PackedStringArray, base: float) -> Dictionary:
	return {"kind": kind, "id": id, "label": label, "price": price,
			"gain": _score(after, tags) - base, "affordable": build.coins >= price}
