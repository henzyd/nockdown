class_name ArrowheadSlot
extends Button
## One arrowhead button: icon, name and uses left (∞ for Blunt). Selected
## slots get a thick teal edge; spent ones grey out.

const SIZE := Vector2(150, 150)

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
	var head := spec.head_color if not disabled else Color(spec.head_color, 0.3)
	# Arrow icon, pointing right, below the uses badge.
	var c := Vector2(size.x / 2.0 - 4, 72)
	var dir := Vector2.RIGHT
	draw_line(c - dir * 40, c + dir * 18, UiTokens.WALNUT if not disabled else ink, 6.0)
	var tip := c + dir * 40
	var side := dir.orthogonal() * 14
	var base := c + dir * 16
	if spec.id == &"broadhead":
		draw_colored_polygon(PackedVector2Array([tip, base + side * 1.3, base - dir * 6, base - side * 1.3]), head)
	else:
		draw_circle(c + dir * 26, 14.0, head)  # a blunt knob
	var font := UiStyle.font(UiTokens.UI_FONT, 700)
	draw_string(font, Vector2(0, 122), spec.display_name, HORIZONTAL_ALIGNMENT_CENTER, size.x, 24, ink)
	var badge := "∞" if uses < 0 else str(uses)
	var badge_pos := Vector2(size.x - 34, 30)
	draw_circle(badge_pos, 20.0, UiTokens.BRASS if uses != 0 else Color(UiTokens.INK, 0.15))
	draw_string(font, badge_pos + Vector2(-20, 9), badge, HORIZONTAL_ALIGNMENT_CENTER, 40, 26, UiTokens.INK)
