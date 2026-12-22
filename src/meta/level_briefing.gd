class_name LevelBriefing
extends RefCounted
## What the player is told before a level starts (docs/PROGRESSION.md §5, §9): the
## level, Power against Threat and the rating, who is in it, which carried arrows
## counter them, and the best next upgrade. Pure data and words: the briefing
## screen draws it, tests read it. It predicts, it never blocks.

const VERDICTS := {
	PowerModel.Rating.EASY: "Easy: your build outclasses this level.",
	PowerModel.Rating.FAIR: "Fair: an even fight.",
	PowerModel.Rating.HARD: "Hard: upgrade or bring counters.",
	PowerModel.Rating.WALL: "Wall: you need more power, but skill and the right arrows can still win it.",
}
## Enemy types in the order they are listed.
const ENEMY_ORDER: PackedStringArray = ["dummy", "archer", "shield", "runner"]

var level := 1
var level_name := ""
var power := 0.0
var threat := 0.0
var ratio := 0.0
var rating: PowerModel.Rating = PowerModel.Rating.FAIR
## Carried specials that counter something in this level, and the Power they add.
var matching := 0
var counter_bonus_pct := 0
var coins := 0
## { kind, count, elite } per enemy type present, in ENEMY_ORDER.
var enemies: Array[Dictionary] = []
## Level tags: enemy types plus "high", "iron" and "stack" (LevelGenerator.tags_of).
var tags := PackedStringArray()
## One per carried special: { id, name, helps, targets (words for what it counters here) }.
var arrows: Array[Dictionary] = []
## Owned specials left at home that would help here: { id, name, targets }.
var spare: Array[Dictionary] = []
## The top UpgradeAdvisor option, or empty when nothing would add Power.
var advice: Dictionary = {}
var waves := 1


static func compose(build: PlayerBuild, level_number: int, stage: StageData, difficulty: LevelDifficulty,
		reached_level: int, arrowheads: ArrowheadSet = null) -> LevelBriefing:
	var b := LevelBriefing.new()
	var heads := arrowheads if arrowheads != null else Config.arrowheads
	b.level = level_number
	b.level_name = stage.name
	b.tags = LevelGenerator.tags_of(stage)
	b.waves = stage.wave_count()
	b.coins = build.coins
	var rated := PowerModel.rate(build, difficulty, b.tags)
	b.power = rated.power
	b.threat = rated.threat
	b.ratio = rated.ratio
	b.rating = rated.rating
	b.matching = rated.matching
	b.counter_bonus_pct = roundi(build.config.counter_bonus * clampi(b.matching, 0, build.config.counter_cap) * 100.0)
	for kind in ENEMY_ORDER:
		var count := 0
		var elites := 0
		for e in stage.enemies:
			if e.type == kind:
				count += 1
				elites += 1 if bool(e.get("elite", false)) else 0
		if count > 0:
			b.enemies.append({"kind": kind, "count": count, "elite": elites})
	for id in build.equipped:
		b.arrows.append(_arrow_entry(build, id, b.tags, heads))
	for id in build.owned_specials:
		if build.equipped.has(id):
			continue
		var entry := _arrow_entry(build, id, b.tags, heads)
		if entry.helps:
			b.spare.append(entry)
	var best := UpgradeAdvisor.top(build, difficulty, b.tags, reached_level, 1)
	if not best.is_empty():
		b.advice = best[0]
	return b


static func _arrow_entry(build: PlayerBuild, id: StringName, tags: PackedStringArray, heads: ArrowheadSet) -> Dictionary:
	var spec := build.specials.find(id)
	var head := heads.find(id)
	var targets := PackedStringArray()
	if spec != null:
		for tag in spec.counters:
			if tags.has(tag):
				targets.append(tag)
	return {"id": str(id), "name": head.display_name if head != null else str(id).capitalize(),
			"helps": not targets.is_empty(), "targets": TagWords.list(targets)}


func rating_label() -> String:
	return PowerModel.label(rating)


func headline() -> String:
	return "Level %d" % level


## "Power 140   ·   Threat 128   ·   Fair"
func rating_line() -> String:
	return "Power %d   ·   Threat %d   ·   %s" % [roundi(power), roundi(threat), rating_label()]


func verdict() -> String:
	return str(VERDICTS[rating])


## "3 dummies, 1 archer (1 elite)"
func enemies_line() -> String:
	var parts := PackedStringArray()
	for e in enemies:
		var text := TagWords.count_text(e.kind, int(e.count))
		if int(e.elite) > 0:
			text += " (%d elite)" % int(e.elite)
		parts.append(text)
	return ", ".join(parts)


func waves_line() -> String:
	return "%d wave%s" % [waves, "" if waves == 1 else "s"]


## One line per carried special: "Broadhead counters archers here" or "Hook-line is not needed here".
func arrow_lines() -> Array[String]:
	var lines: Array[String] = []
	for a in arrows:
		lines.append("%s counters %s here" % [a.name, a.targets] if a.helps else "%s is not needed here" % a.name)
	return lines


## What the carried arrows add, or why nothing: one line.
func counter_line() -> String:
	if arrows.is_empty():
		return "No special arrows carried. Blunt only."
	if matching == 0:
		return "None of your carried arrows counter this level."
	return "Counter bonus: +%d%% Power (%d of %d arrows match)" % [counter_bonus_pct, matching, arrows.size()]


## "In your trunk: Tack counters archers" or empty.
func spare_line() -> String:
	if spare.is_empty():
		return ""
	var parts := PackedStringArray()
	for s in spare:
		parts.append("%s counters %s" % [s.name, s.targets])
	return "Not carried but would help: " + "; ".join(parts)


## The top upgrade hint, or empty.
func advice_line() -> String:
	if advice.is_empty():
		return ""
	var line := "Next upgrade: %s (+%d Power, %s)" % [advice.label, roundi(float(advice.gain)), ShopModel.coins_text(int(advice.price))]
	if not bool(advice.affordable):
		line += ", %s more to go" % ShopModel.coins_text(int(advice.price) - coins)
	return line


## Everything the briefing says, in order, for tests and logs.
func text() -> String:
	var lines: Array[String] = [headline() + "   ·   " + level_name, rating_line(), verdict(), enemies_line(), waves_line(), counter_line()]
	lines.append_array(arrow_lines())
	lines.append(spare_line())
	lines.append(advice_line())
	return "\n".join(lines.filter(func(l: String) -> bool: return not l.is_empty()))
