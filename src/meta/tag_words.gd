class_name TagWords
extends RefCounted
## Plain words for the enemy types and level tags that specials counter
## (SpecialCatalog.TAGS), shared by the shop and the level briefing.

const PLURAL := {
	"dummy": "dummies", "archer": "archers", "shield": "shield bearers", "runner": "runners",
	"stack": "crate stacks", "high": "high perches", "iron": "iron crates",
}
const SINGULAR := {
	"dummy": "dummy", "archer": "archer", "shield": "shield bearer", "runner": "runner",
	"stack": "crate stack", "high": "high perch", "iron": "iron crate",
}


static func plural(tag: String) -> String:
	return str(PLURAL.get(tag, tag))


static func count_text(tag: String, count: int) -> String:
	return "%d %s" % [count, str(SINGULAR.get(tag, tag)) if count == 1 else plural(tag)]


## "archers, high perches"
static func list(tags: PackedStringArray) -> String:
	var words := PackedStringArray()
	for tag in tags:
		words.append(plural(tag))
	return ", ".join(words)
