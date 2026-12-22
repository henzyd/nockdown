class_name ArrowheadSlot
extends Button
## One arrowhead button: icon, name and uses left (∞ for Blunt). Selected
## slots get a thick teal edge; spent ones grey out.

## 110 px is about 48 dp on a phone: the smallest touch target allowed (CLAUDE.md).
const SIZE := Vector2(110, 110)

var spec: ArrowheadSpec
var uses := -1
var is_selected := false


func _init(p_spec: ArrowheadSpec) -> void:
	spec = p_spec
	custom_minimum_size = SIZE
	focus_mode = Control.FOCUS_NONE
	tooltip_text = "%s: %s" % [spec.display_name, spec.blurb]


func refresh(p_uses: int, p_selected: bool) -> void:
	uses = p_uses
	is_selected = p_selected
	disabled = uses == 0
	var edge := UiTokens.TEAL if is_selected else UiTokens.WALNUT
	var fill := UiTokens.PAPER_SOFT if not disabled else Color(UiTokens.PAPER, 0.6)
	var normal := UiStyle.box(fill, edge, 22, 8 if is_selected else 3)
	for state in ["normal", "hover", "pressed", "disabled"]:
		add_theme_stylebox_override(state, normal)
	queue_redraw()


func _draw() -> void:
	var ink := UiTokens.INK if not disabled else Color(UiTokens.INK, 0.3)
	draw_icon(self, Vector2(size.x / 2.0 - 6, 54), spec, disabled)
	var font := UiStyle.font(UiTokens.UI_FONT, 700)
	draw_string(font, Vector2(0, 96), spec.display_name, HORIZONTAL_ALIGNMENT_CENTER, size.x, 17, ink)
	var badge := "∞" if uses < 0 else str(uses)
	var badge_pos := Vector2(size.x - 22, 22)
	draw_circle(badge_pos, 15.0, UiTokens.BRASS if uses != 0 else Color(UiTokens.INK, 0.15))
	draw_string(font, badge_pos + Vector2(-15, 7), badge, HORIZONTAL_ALIGNMENT_CENTER, 30, 20, UiTokens.INK)


## The arrow icon, pointing right, centred on `c`: a shaft and the head in its colour.
## Shared with the loadout picker's tiles.
static func draw_icon(canvas: CanvasItem, c: Vector2, head_spec: ArrowheadSpec, dim := false) -> void:
	var ink := UiTokens.INK if not dim else Color(UiTokens.INK, 0.3)
	var head := head_spec.head_color if not dim else Color(head_spec.head_color, 0.3)
	var dir := Vector2.RIGHT
	canvas.draw_line(c - dir * 30, c + dir * 14, UiTokens.WALNUT if not dim else ink, 5.0)
	var tip := c + dir * 30
	var side := dir.orthogonal() * 10
	var base := c + dir * 12
	if head_spec.id == &"broadhead":
		canvas.draw_colored_polygon(PackedVector2Array([tip, base + side * 1.3, base - dir * 5, base - side * 1.3]), head)
	else:
		canvas.draw_circle(c + dir * 20, 10.0, head)  # a blunt knob
