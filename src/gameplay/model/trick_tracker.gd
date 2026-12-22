class_name TrickTracker
extends RefCounted
## Watches a stage for its trick shot, the third star (docs/GDD.md §3.6).
## A trick is data in the stage file ("trick": { "type": ..., ... }); only
## these types exist, because the game must be able to detect them:
##
## - "multi_knock" { "count": n }: n enemies go down to one arrow (each
##   knockdown counts for the latest arrow loosed before it).
## - "windup_hit": hit an archer while it is winding up.
## - "zone_hit" { "zone": "head"|"chest"|"legs", "enemy": type, "arrowhead": id }:
##   land that hit on that kind of enemy (damage or not). "enemy" and
##   "arrowhead" are optional filters.
## - "arrows_at_most" { "count": n }: clear the stage with n arrows or fewer.

const TYPES: PackedStringArray = ["multi_knock", "windup_hit", "zone_hit", "arrows_at_most"]
const ZONES := {"head": HitZones.Zone.HEAD, "chest": HitZones.Zone.CHEST, "legs": HitZones.Zone.LEGS}

var type: String
var spec: Dictionary
var done := false
var _arrows := 0
## arrow number -> knockdowns credited to it
var _knocks := {}


func _init(p_spec: Dictionary) -> void:
	spec = p_spec
	type = str(spec.get("type", ""))


## Problems with a trick spec; empty means usable. Used by StageValidator.
static func check(p_spec: Dictionary) -> PackedStringArray:
	var errors := PackedStringArray()
	var t := str(p_spec.get("type", ""))
	if not TYPES.has(t):
		errors.append("trick.type: unknown trick '%s'" % t)
	elif t in ["multi_knock", "arrows_at_most"] and not _is_count(p_spec.get("count")):
		errors.append("trick.count: expected a whole number of at least 1")
	elif t == "zone_hit" and not ZONES.has(str(p_spec.get("zone", ""))):
		errors.append("trick.zone: expected head, chest or legs")
	if str(p_spec.get("text", "")).is_empty():
		errors.append("trick.text: describe the trick for the result screen")
	return errors


static func _is_count(value: Variant) -> bool:
	return (value is float or value is int) and float(value) == floorf(float(value)) and int(value) >= 1


func arrow_loosed() -> void:
	_arrows += 1


func enemy_down() -> void:
	if type == "multi_knock" and _arrows > 0:
		_knocks[_arrows] = int(_knocks.get(_arrows, 0)) + 1
		if _knocks[_arrows] >= int(spec.count):
			done = true


func enemy_hit(enemy_type: String, zone: HitZones.Zone, during_windup: bool, arrowhead_id: StringName = &"blunt") -> void:
	match type:
		"windup_hit":
			if during_windup:
				done = true
		"zone_hit":
			var right_enemy := enemy_type == str(spec.get("enemy", enemy_type))
			var right_head := str(arrowhead_id) == str(spec.get("arrowhead", arrowhead_id))
			if right_enemy and right_head and zone == ZONES.get(str(spec.zone), -1):
				done = true


func stage_cleared() -> void:
	if type == "arrows_at_most" and _arrows <= int(spec.count):
		done = true
