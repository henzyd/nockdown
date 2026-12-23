class_name ArrowheadBar
extends CanvasLayer
## The arrowhead selector: one ArrowheadSlot per carried arrowhead, in a
## compact row in the top-right corner, left of the pause button, out of the way
## of the play area. A draw can start anywhere else on screen. Hidden when only
## Blunt is carried.

## The right margin leaves room for the pause button (PauseControl) and a gap.
const MARGIN := Vector2(32 + UiTokens.TOUCH_MIN + 20, 24)
const GAP := 10

var quiver: Quiver
var slots: Array[ArrowheadSlot] = []


func _init(p_quiver: Quiver) -> void:
	quiver = p_quiver
	layer = 5
	var row := HBoxContainer.new()
	row.name = "Row"
	row.add_theme_constant_override("separation", GAP)
	row.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE)
	row.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	row.offset_right = -MARGIN.x
	row.offset_left = -MARGIN.x
	row.offset_top = MARGIN.y
	add_child(row)
	for i in quiver.slots.size():
		var slot := ArrowheadSlot.new(quiver.slots[i])
		slot.name = "Slot_%s" % quiver.slots[i].id
		slot.pressed.connect(quiver.select.bind(i))
		slot.button_down.connect(Audio.play.bind(&"select", 1.0))
		row.add_child(slot)
		slots.append(slot)
	visible = slots.size() > 1
	quiver.changed.connect(refresh)
	refresh()


func refresh() -> void:
	for i in slots.size():
		slots[i].refresh(quiver.uses_left(i), i == quiver.selected)
