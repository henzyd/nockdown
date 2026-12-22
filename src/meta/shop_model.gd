class_name ShopModel
extends RefCounted
## What the shop screen shows, as plain data (docs/PROGRESSION.md §2–§4). Pure
## rules: the screen draws these rows and calls PlayerBuild to buy, so the
## numbers and the words are tested without a single Node. Nothing here is ever
## gated by Power: a purchase can be refused only for coins, a level not yet
## reached, or an item already owned or maxed.

## Hero stats in display order: key, suffix. "hearts" and "reduction" have their own words.
const HERO_STATS := [
	["bite", "damage"], ["shove", "shove"], ["speed", "arrow speed"], ["sight", "sight line"],
	["focus", "focus time"], ["coin", "coins"],
]
const GEAR_SLOTS: Array[Gear.Slot] = [Gear.Slot.BOW, Gear.Slot.HELMET, Gear.Slot.VEST]
const GEAR_BLURBS := {
	Gear.Slot.BOW: "Draw and aim",
	Gear.Slot.HELMET: "Fewer hits that hurt",
	Gear.Slot.VEST: "More hearts",
}


## 1240 -> "1,240".
static func number(value: int) -> String:
	var digits := str(absi(value))
	var out := ""
	for i in digits.length():
		if i > 0 and (digits.length() - i) % 3 == 0:
			out += ","
		out += digits[i]
	return ("-" if value < 0 else "") + out


static func coins_text(value: int) -> String:
	return "%s coin%s" % [number(value), "" if value == 1 else "s"]


## --- Gear -----------------------------------------------------------------

## One gear slot: { kind, id (Gear.Slot), name, blurb, tier, tier_cap, price (-1 maxed), maxed,
## affordable, change (stat words), power_gain }.
static func gear_row(build: PlayerBuild, slot: Gear.Slot) -> Dictionary:
	var price := build.next_gear_price(slot)
	var row := {
		"kind": "gear", "id": int(slot), "name": Gear.slot_name(slot), "blurb": GEAR_BLURBS[slot],
		"tier": build.tiers[slot], "tier_cap": build.config.gear_tier_cap, "price": price,
		"maxed": price < 0, "affordable": price >= 0 and build.coins >= price,
		"change": "", "power_gain": 0.0,
	}
	if price >= 0:
		var next_tiers := build.tiers.duplicate()
		next_tiers[slot] += 1
		var now := build.stats()
		var after := _compose(build, next_tiers, build.quiver_tier)
		row.change = _gear_change(slot, now, after)
		row.power_gain = _power(build, after) - _power(build, now)
	return row


## The quiver: three tiers, each one more use of every special.
static func quiver_row(build: PlayerBuild) -> Dictionary:
	var price := build.next_quiver_price()
	var cap := build.config.quiver_prices.size()
	var row := {
		"kind": "quiver", "id": 0, "name": "Quiver", "blurb": "More uses of every special arrow",
		"tier": build.quiver_tier, "tier_cap": cap, "price": price, "maxed": price < 0,
		"affordable": price >= 0 and build.coins >= price, "change": "", "power_gain": 0.0,
	}
	if price >= 0:
		var now := build.stats()
		var after := _compose(build, build.tiers, build.quiver_tier + 1)
		row.change = "+1 use of every special arrow, +%d%% Power" % roundi(build.config.quiver_power_per_tier * 100.0)
		row.power_gain = _power(build, after) - _power(build, now)
	return row


static func gear_rows(build: PlayerBuild) -> Array[Dictionary]:
	var rows: Array[Dictionary] = []
	for slot in GEAR_SLOTS:
		rows.append(gear_row(build, slot))
	rows.append(quiver_row(build))
	return rows


## --- Heroes -----------------------------------------------------------------

## Every hero: { kind, id, name, price, owned, active, affordable, look, blurb, bonuses (words),
## power_delta (Power if this hero were active, minus now) }.
static func hero_rows(build: PlayerBuild) -> Array[Dictionary]:
	var rows: Array[Dictionary] = []
	var now_power := build.power()
	for hero in build.heroes.heroes:
		var owned := build.owned_heroes.has(hero.id)
		var swapped := PlayerStats.compose(build.config, build.tiers[Gear.Slot.BOW], build.tiers[Gear.Slot.HELMET],
				build.tiers[Gear.Slot.VEST], build.quiver_tier, hero, build.base_health)
		rows.append({
			"kind": "hero", "id": str(hero.id), "name": hero.display_name, "price": hero.price,
			"owned": owned, "active": build.hero == hero.id,
			"affordable": not owned and build.coins >= hero.price,
			"look": hero.look.substr(0, 1).to_upper() + hero.look.substr(1), "blurb": hero.blurb, "bonuses": bonus_text(hero),
			"power_delta": _power(build, swapped) - now_power,
		})
	return rows


## "+1 heart, −3% damage taken", or "No bonuses".
static func bonus_text(hero: HeroSpec) -> String:
	var parts := PackedStringArray()
	for entry in HERO_STATS:
		var value := hero.bonus(entry[0])
		if value > 0.0:
			parts.append("+%d%% %s" % [roundi(value * 100.0), entry[1]])
	var hearts := hero.bonus("hearts")
	if hearts > 0.0:
		parts.append("+%s heart%s" % [_trim(hearts), "" if is_equal_approx(hearts, 1.0) else "s"])
	var reduction := hero.bonus("reduction")
	if reduction > 0.0:
		parts.append("−%d%% damage taken" % roundi(reduction * 100.0))
	return ", ".join(parts) if not parts.is_empty() else "No bonuses"


## --- Special arrows ---------------------------------------------------------

## Every special in the store: { kind, id, name, blurb, price, unlock_level, owned, equipped, locked,
## affordable, uses (per level, with the quiver), counters (words) }.
static func arrow_rows(build: PlayerBuild, reached_level: int, arrowheads: ArrowheadSet = null) -> Array[Dictionary]:
	var heads := arrowheads if arrowheads != null else Config.arrowheads
	var rows: Array[Dictionary] = []
	for spec in build.specials.specials:
		var head := heads.find(spec.id)
		var owned := build.owned_specials.has(spec.id)
		var base_uses := head.uses_per_stage if head != null else -1
		rows.append({
			"kind": "arrow", "id": str(spec.id),
			"name": head.display_name if head != null else str(spec.id).capitalize(),
			"blurb": head.blurb if head != null else "",
			"price": spec.price, "unlock_level": spec.unlock_level, "owned": owned,
			"equipped": build.equipped.has(spec.id),
			"locked": not owned and reached_level < spec.unlock_level,
			"affordable": not owned and reached_level >= spec.unlock_level and build.coins >= spec.price,
			"uses": -1 if base_uses < 0 else base_uses + build.quiver_tier,
			"counters": TagWords.list(spec.counters),
		})
	return rows


## --- Words for what just happened ----------------------------------------------

## One line for the shop's status bar after a purchase attempt. `price` is what the item costs.
static func outcome_text(result: PlayerBuild.Buy, what: String, price: int, coins: int) -> String:
	match result:
		PlayerBuild.Buy.OK:
			return "Bought %s for %s." % [what, coins_text(price)]
		PlayerBuild.Buy.NOT_ENOUGH_COINS:
			return "%s more to go for %s." % [coins_text(price - coins), what]
		PlayerBuild.Buy.MAXED:
			return "%s is fully upgraded." % what
		PlayerBuild.Buy.LOCKED:
			return "%s is not in the store yet. Keep climbing." % what
		PlayerBuild.Buy.OWNED:
			return "You already own %s." % what
	return "Nothing to buy."


## --- Internals ---------------------------------------------------------------

static func _compose(build: PlayerBuild, tiers: Array[int], quiver: int) -> PlayerStats:
	return PlayerStats.compose(build.config, tiers[Gear.Slot.BOW], tiers[Gear.Slot.HELMET], tiers[Gear.Slot.VEST],
			quiver, build.heroes.find(build.hero), build.base_health)


static func _power(build: PlayerBuild, stats: PlayerStats) -> float:
	return stats.power(build.config, build.base_health)


## What the next tier changes, in the stat's own terms: "+4.0% damage, +1.2% shove, ...".
static func _gear_change(slot: Gear.Slot, now: PlayerStats, after: PlayerStats) -> String:
	var parts := PackedStringArray()
	match slot:
		Gear.Slot.BOW:
			parts.append(_percent(after.bite_mult - now.bite_mult, "damage"))
			parts.append(_percent(after.shove_mult - now.shove_mult, "shove"))
			parts.append(_percent(after.speed_mult - now.speed_mult, "arrow speed"))
			parts.append(_percent(after.sight_mult - now.sight_mult, "sight line"))
		Gear.Slot.HELMET:
			parts.append(_percent(after.damage_taken_mult - now.damage_taken_mult, "damage taken"))
		Gear.Slot.VEST:
			var hearts := after.max_health - now.max_health
			if hearts > 0.0005:
				parts.append("+%.2f hearts" % hearts)
	var kept := PackedStringArray()
	for part in parts:
		if not part.is_empty():
			kept.append(part)
	if kept.is_empty():
		return "No stat change: your hero's bonus already covers it"
	return ", ".join(kept)


## A change in a multiplier as a signed percentage of the base ("+4.0% damage"); empty when none.
static func _percent(delta: float, label: String) -> String:
	if absf(delta) < 0.0005:
		return ""
	return "%s%.1f%% %s" % ["+" if delta > 0.0 else "−", absf(delta) * 100.0, label]


## 3.0 -> "3", 0.17 -> "0.17": no trailing zeros.
static func _trim(value: float) -> String:
	var text := "%.2f" % value
	if text.contains("."):
		text = text.rstrip("0").rstrip(".")
	return text
