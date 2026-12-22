class_name PlayerBuild
extends RefCounted
## Everything the player owns and has bought: coins, gear tiers, quiver, heroes
## and special arrows (docs/PROGRESSION.md). Pure rules, no Nodes and no
## files; PlayerProgress holds the live instance and SaveService persists it.

signal changed

## Result of a purchase.
enum Buy { OK, NOT_ENOUGH_COINS, MAXED, LOCKED, OWNED, UNKNOWN }

var coins := 0
## Owned tier per Gear.Slot, in Slot order.
var tiers: Array[int] = [0, 0, 0]
var quiver_tier := 0
var owned_heroes: Array[StringName] = [HeroCatalog.STARTER]
var hero: StringName = HeroCatalog.STARTER
var owned_specials: Array[StringName] = []
## Specials carried into levels (at most ArrowheadSet.MAX_SPECIALS).
var equipped: Array[StringName] = []
var config: ProgressionConfig
var heroes: HeroCatalog
var specials: SpecialCatalog
var base_health := 3.0


func _init(p_config: ProgressionConfig = null, p_heroes: HeroCatalog = null, p_specials: SpecialCatalog = null) -> void:
	config = p_config if p_config != null else Config.progression
	heroes = p_heroes if p_heroes != null else Config.heroes
	specials = p_specials if p_specials != null else Config.specials
	base_health = float(Config.enemies.player_health)
	owned_specials = specials.free_ids()
	for id in owned_specials:
		if equipped.size() < ArrowheadSet.MAX_SPECIALS:
			equipped.append(id)


func earn(amount: int) -> void:
	if amount <= 0:
		return
	coins += amount
	changed.emit()


## Coins for the next tier of a slot, or -1 when it is maxed.
func next_gear_price(slot: Gear.Slot) -> int:
	return Gear.price(config, tiers[slot] + 1)


func upgrade_gear(slot: Gear.Slot) -> Buy:
	var price := next_gear_price(slot)
	if price < 0:
		return Buy.MAXED
	if coins < price:
		return Buy.NOT_ENOUGH_COINS
	coins -= price
	tiers[slot] += 1
	changed.emit()
	return Buy.OK


func next_quiver_price() -> int:
	return config.quiver_prices[quiver_tier] if quiver_tier < config.quiver_prices.size() else -1


func upgrade_quiver() -> Buy:
	var price := next_quiver_price()
	if price < 0:
		return Buy.MAXED
	if coins < price:
		return Buy.NOT_ENOUGH_COINS
	coins -= price
	quiver_tier += 1
	changed.emit()
	return Buy.OK


func buy_hero(id: StringName) -> Buy:
	var spec := heroes.find(id)
	if spec == null:
		return Buy.UNKNOWN
	if owned_heroes.has(id):
		return Buy.OWNED
	if coins < spec.price:
		return Buy.NOT_ENOUGH_COINS
	coins -= spec.price
	owned_heroes.append(id)
	changed.emit()
	return Buy.OK


## Switches the active hero. Only owned heroes can be selected.
func select_hero(id: StringName) -> bool:
	if not owned_heroes.has(id):
		return false
	hero = id
	changed.emit()
	return true


## `reached_level` is the highest level the player has reached (cleared + 1).
func buy_special(id: StringName, reached_level: int) -> Buy:
	var spec := specials.find(id)
	if spec == null:
		return Buy.UNKNOWN
	if owned_specials.has(id):
		return Buy.OWNED
	if reached_level < spec.unlock_level:
		return Buy.LOCKED
	if coins < spec.price:
		return Buy.NOT_ENOUGH_COINS
	coins -= spec.price
	owned_specials.append(id)
	if equipped.size() < ArrowheadSet.MAX_SPECIALS:
		equipped.append(id)
	changed.emit()
	return Buy.OK


## Puts an owned special in the loadout, replacing the oldest when full.
func equip(id: StringName) -> bool:
	if not owned_specials.has(id) or equipped.has(id):
		return false
	if equipped.size() >= ArrowheadSet.MAX_SPECIALS:
		equipped.remove_at(0)
	equipped.append(id)
	changed.emit()
	return true


## Puts an owned special in loadout slot `index` (0-based; at or past the end means
## the next empty slot). One already carried elsewhere swaps places with what is there.
func equip_at(id: StringName, index: int) -> bool:
	if not owned_specials.has(id) or index < 0 or index >= ArrowheadSet.MAX_SPECIALS:
		return false
	var from := equipped.find(id)
	if from == index:
		return false
	if index >= equipped.size():
		if from >= 0:
			equipped.remove_at(from)
		equipped.append(id)
	elif from >= 0:
		equipped[from] = equipped[index]
		equipped[index] = id
	else:
		equipped[index] = id
	changed.emit()
	return true


## Replaces the whole loadout, keeping only owned specials, once each, at most three.
func set_loadout(ids: Array[StringName]) -> void:
	var next: Array[StringName] = []
	for id in ids:
		if owned_specials.has(id) and not next.has(id) and next.size() < ArrowheadSet.MAX_SPECIALS:
			next.append(id)
	if next == equipped:
		return
	equipped = next
	changed.emit()


func unequip(id: StringName) -> void:
	if equipped.has(id):
		equipped.erase(id)
		changed.emit()


func stats() -> PlayerStats:
	return PlayerStats.compose(config, tiers[Gear.Slot.BOW], tiers[Gear.Slot.HELMET], tiers[Gear.Slot.VEST],
			quiver_tier, heroes.find(hero), base_health)


func power() -> float:
	return stats().power(config, base_health)


func to_dict() -> Dictionary:
	return {
		"coins": coins,
		"tiers": tiers.duplicate(),
		"quiver": quiver_tier,
		"heroes": owned_heroes.map(func(id: StringName) -> String: return String(id)),
		"hero": String(hero),
		"specials": owned_specials.map(func(id: StringName) -> String: return String(id)),
		"equipped": equipped.map(func(id: StringName) -> String: return String(id)),
	}


## Rebuilds a build from saved data, clamping and dropping anything unknown or malformed.
static func from_dict(data: Dictionary, p_config: ProgressionConfig = null, p_heroes: HeroCatalog = null,
		p_specials: SpecialCatalog = null) -> PlayerBuild:
	var build := PlayerBuild.new(p_config, p_heroes, p_specials)
	build.coins = maxi(0, int(data.get("coins", 0)))
	var raw_tiers: Variant = data.get("tiers", [])
	if raw_tiers is Array:
		for i in mini(raw_tiers.size(), 3):
			build.tiers[i] = clampi(int(raw_tiers[i]), 0, build.config.gear_tier_cap)
	build.quiver_tier = clampi(int(data.get("quiver", 0)), 0, build.config.quiver_prices.size())
	var owned: Variant = data.get("heroes", [])
	if owned is Array:
		for id in owned:
			if build.heroes.has(StringName(str(id))) and not build.owned_heroes.has(StringName(str(id))):
				build.owned_heroes.append(StringName(str(id)))
	var wanted := StringName(str(data.get("hero", HeroCatalog.STARTER)))
	build.hero = wanted if build.owned_heroes.has(wanted) else HeroCatalog.STARTER
	var specials_raw: Variant = data.get("specials", [])
	if specials_raw is Array:
		for id in specials_raw:
			var sid := StringName(str(id))
			if build.specials.find(sid) != null and not build.owned_specials.has(sid):
				build.owned_specials.append(sid)
	var equipped_raw: Variant = data.get("equipped", null)
	if equipped_raw is Array:
		build.equipped.clear()
		for id in equipped_raw:
			var eid := StringName(str(id))
			if build.owned_specials.has(eid) and not build.equipped.has(eid) and build.equipped.size() < ArrowheadSet.MAX_SPECIALS:
				build.equipped.append(eid)
	return build
