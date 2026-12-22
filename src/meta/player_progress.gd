class_name PlayerProgress
extends RefCounted
## Stage progress: which stars each stage has earned. Pure data and rules (no
## Nodes, no files); SaveService owns the live instance and persists it.
##
## Stars are kept per star, not per run: earn "no hits" on one try and the
## trick shot on another and the stage shows both (docs/GDD.md §3.6).

## Any change. SaveService listens to this one.
signal changed

## stage_id -> { "stars": [clear, no_hits, trick], "attempts": int, "best_arrows": int }
var stages: Dictionary = {}


## Records an attempt. Returns, per Star, whether this attempt earned it for
## the first time (for "new!" marks on the result screen).
func record(result: StageResult) -> Array[bool]:
	var entry := _entry(result.stage_id)
	entry.attempts = int(entry.attempts) + 1
	var earned := result.stars()
	var first: Array[bool] = []
	for i in earned.size():
		var is_new: bool = earned[i] and not entry.stars[i]
		first.append(is_new)
		if earned[i]:
			entry.stars[i] = true
	if result.cleared and (int(entry.best_arrows) == 0 or result.arrows < int(entry.best_arrows)):
		entry.best_arrows = result.arrows
	changed.emit()
	return first


func stars(stage_id: String) -> Array[bool]:
	var out: Array[bool] = [false, false, false]
	if stages.has(stage_id):
		for i in 3:
			out[i] = bool(stages[stage_id].stars[i])
	return out


func is_cleared(stage_id: String) -> bool:
	return stars(stage_id)[StageResult.Star.CLEAR]


func star_total() -> int:
	var total := 0
	for stage_id: String in stages:
		total += stars(stage_id).count(true)
	return total


func to_dict() -> Dictionary:
	return {"stages": stages.duplicate(true)}


## Builds progress from saved data, skipping anything malformed.
static func from_dict(data: Dictionary) -> PlayerProgress:
	var progress := PlayerProgress.new()
	var raw: Variant = data.get("stages", {})
	if not raw is Dictionary:
		return progress
	for stage_id: Variant in raw:
		var item: Variant = raw[stage_id]
		if not item is Dictionary or not item.get("stars") is Array or item.stars.size() != 3:
			continue
		var entry := progress._entry(str(stage_id))
		for i in 3:
			entry.stars[i] = bool(item.stars[i])
		entry.attempts = int(item.get("attempts", 0))
		entry.best_arrows = int(item.get("best_arrows", 0))
	return progress


func _entry(stage_id: String) -> Dictionary:
	if not stages.has(stage_id):
		stages[stage_id] = {"stars": [false, false, false], "attempts": 0, "best_arrows": 0}
	return stages[stage_id]
