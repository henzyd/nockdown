class_name Quiver
extends RefCounted
## The arrowheads carried into one stage and their uses left. A new Quiver
## per stage is the refill (docs/GDD.md §3.4). Blunt never runs out; when a
## special runs out the selection falls back to Blunt.

signal changed

var slots: Array[ArrowheadSpec] = []
var selected := 0
## arrowhead id -> uses left (unlimited arrowheads are not listed)
var _uses := {}


## `ids` in slot order; unknown ids are skipped. Blunt is always slot 0.
## `extra_uses` is added to every special's uses (the quiver upgrade).
func _init(ids: Array[StringName], arrowheads: ArrowheadSet, extra_uses := 0) -> void:
	var blunt := arrowheads.find(&"blunt")
	if blunt != null:
		slots.append(blunt)
	for id in ids:
		var spec := arrowheads.find(id)
		if spec == null or slots.has(spec):
			continue
		if slots.size() > ArrowheadSet.MAX_SPECIALS:
			break
		slots.append(spec)
		if not spec.is_unlimited():
			_uses[spec.id] = spec.uses_per_stage + extra_uses


func current() -> ArrowheadSpec:
	return slots[selected] if selected < slots.size() else null


func uses_left(index: int) -> int:
	var spec := slots[index]
	return -1 if spec.is_unlimited() else int(_uses.get(spec.id, 0))


func can_select(index: int) -> bool:
	return index >= 0 and index < slots.size() and uses_left(index) != 0


func select(index: int) -> bool:
	if not can_select(index):
		return false
	selected = index
	changed.emit()
	return true


## Takes one arrow of the selected type and returns its spec.
func take() -> ArrowheadSpec:
	var spec := current()
	if spec != null and not spec.is_unlimited():
		_uses[spec.id] = maxi(0, int(_uses[spec.id]) - 1)
		if _uses[spec.id] == 0:
			selected = 0  # back to Blunt
	changed.emit()
	return spec
