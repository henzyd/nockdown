class_name ArrowheadBar
extends CanvasLayer
## The arrowhead selector: one ArrowheadSlot per carried arrowhead, in a
## column on the left edge, where the left thumb rests (the right two-thirds
## of the screen is for aiming). Hidden when only Blunt is carried.

const MARGIN := Vector2(40, 40)
const GAP := 16

var quiver: Quiver
var slots: Array[ArrowheadSlot] = []


func _init(p_quiver: Quiver) -> void:
	quiver = p_quiver
	layer = 5
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", GAP)
	column.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	column.grow_vertical = Control.GROW_DIRECTION_BEGIN
	column.position = Vector2(MARGIN.x, -MARGIN.y)
	add_child(column)
	for i in quiver.slots.size():
		var slot := ArrowheadSlot.new(quiver.slots[i])
		slot.name = "Slot_%s" % quiver.slots[i].id
		slot.pressed.connect(quiver.select.bind(i))
		column.add_child(slot)
		slots.append(slot)
	visible = slots.size() > 1
	quiver.changed.connect(refresh)
	refresh()


func refresh() -> void:
	for i in slots.size():
		slots[i].refresh(quiver.uses_left(i), i == quiver.selected)
