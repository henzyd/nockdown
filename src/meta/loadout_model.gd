class_name LoadoutModel
extends RefCounted
## The before-level loadout picker as plain data (docs/ARROWHEADS.md, docs/PROGRESSION.md §14):
## one tile per special arrow, which slot a tap fills, and the loadout the briefing suggests
## for a level. Pure rules over PlayerBuild: the picker screen draws these and calls
## PlayerBuild.equip_at / set_loadout, so every change is a tested one.

## Why a tile cannot be carried yet.
enum State { CARRIED, OWNED, FOR_SALE, LOCKED }


## One tile per special in store order: { id, name, blurb, state, slot (index in the loadout
## or -1), helps, targets (words for what it counters here), uses, price, unlock_level,
## affordable }.
static func tiles(build: PlayerBuild, tags: PackedStringArray, reached_level: int,
		heads: ArrowheadSet = null) -> Array[Dictionary]:
	var arrowheads := heads if heads != null else Config.arrowheads
	var out: Array[Dictionary] = []
	for spec in build.specials.specials:
		out.append(tile(build, spec.id, tags, reached_level, arrowheads))
	return out


static func tile(build: PlayerBuild, id: StringName, tags: PackedStringArray, reached_level: int,
		heads: ArrowheadSet = null) -> Dictionary:
	var arrowheads := heads if heads != null else Config.arrowheads
	var spec := build.specials.find(id)
	var head := arrowheads.find(id)
	var hits := targets_here(build, id, tags)
	var state := State.LOCKED
	if build.equipped.has(id):
		state = State.CARRIED
	elif build.owned_specials.has(id):
		state = State.OWNED
	elif spec != null and reached_level >= spec.unlock_level:
		state = State.FOR_SALE
	var price := spec.price if spec != null else 0
	return {
		"id": id,
		"name": head.display_name if head != null else str(id).capitalize(),
		"blurb": head.blurb if head != null else "",
		"state": state,
		"slot": build.equipped.find(id),
		"helps": not hits.is_empty(),
		"targets": TagWords.list(hits),
		"uses": (head.uses_per_stage + build.stats().special_extra_uses) if head != null else 0,
		"price": price,
		"unlock_level": spec.unlock_level if spec != null else 1,
		"affordable": build.coins >= price,
	}


## The level tags an arrow counters, in the catalog's order.
static func targets_here(build: PlayerBuild, id: StringName, tags: PackedStringArray) -> PackedStringArray:
	var hits := PackedStringArray()
	var spec := build.specials.find(id)
	if spec != null:
		for tag in spec.counters:
			if tags.has(tag):
				hits.append(tag)
	return hits


## The slot a tap on an owned arrow fills: the first empty one, else the first whose arrow
## does nothing here, else the first.
static func target_slot(build: PlayerBuild, tags: PackedStringArray) -> int:
	if build.equipped.size() < ArrowheadSet.MAX_SPECIALS:
		return build.equipped.size()
	for i in build.equipped.size():
		if targets_here(build, build.equipped[i], tags).is_empty():
			return i
	return 0


## The best three owned arrows for a level: the ones that counter the most of it first (ties
## keep what is carried, then store order), then the carried ones, then any other owned.
static func suggest(build: PlayerBuild, tags: PackedStringArray) -> Array[StringName]:
	var ranked: Array[Dictionary] = []
	var order := 0
	for spec in build.specials.specials:
		if not build.owned_specials.has(spec.id):
			continue
		ranked.append({"id": spec.id, "score": targets_here(build, spec.id, tags).size(),
				"carried": build.equipped.has(spec.id), "order": order})
		order += 1
	ranked.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		if a.score != b.score:
			return a.score > b.score
		if a.carried != b.carried:
			return a.carried
		return a.order < b.order)
	var out: Array[StringName] = []
	for entry in ranked:
		if out.size() < ArrowheadSet.MAX_SPECIALS:
			out.append(entry.id)
	return out


## What the line under the picker says about a tile when it is tapped.
static func info(t: Dictionary) -> String:
	var text := "%s: %s" % [t.name, t.blurb]
	if bool(t.helps):
		text += " Good here against %s." % t.targets
	match int(t.state):
		State.FOR_SALE:
			text += " In the shop for %s." % ShopModel.coins_text(int(t.price))
		State.LOCKED:
			text += " Reaches the shop at level %d." % int(t.unlock_level)
	return text
