class_name LoadoutTile
extends Button
## One arrow in the loadout picker: a slot in the carried row or a tile in the trunk grid.
## Drawn like the in-level selector (ArrowheadSlot.draw_icon) so the player sees the same
## button before and during a level. A teal tick marks an arrow that counters this level;
## a brass badge counts uses; for-sale and locked tiles are faded and say why.

## Same size as the in-level selector: 110 px is about 48 dp (CLAUDE.md touch rule).
const SIZE := Vector2(110, 110)

var spec: ArrowheadSpec
## Badge text in the top-right corner ("3", "∞", or empty for none).
var badge := ""
## Small line under the name in place of it when set ("Level 25", "500").
var note := ""
var helps := false
var faded := false
var selected := false
var carried := false


func _init() -> void:
	custom_minimum_size = SIZE
	focus_mode = Control.FOCUS_NONE


## Shows `p_spec` (null for an empty slot). `selected` draws the thick teal edge.
func show_arrow(p_spec: ArrowheadSpec, p_badge := "", p_note := "", p_helps := false, p_faded := false,
		p_selected := false, p_carried := false) -> void:
	spec = p_spec
	badge = p_badge
	note = p_note
	helps = p_helps
	faded = p_faded
	selected = p_selected
	carried = p_carried
	tooltip_text = "" if spec == null else "%s: %s" % [spec.display_name, spec.blurb]
	var edge := UiTokens.TEAL if selected or carried else UiTokens.WALNUT
	var fill := UiTokens.PAPER_SOFT if not faded else Color(UiTokens.PAPER, 0.6)
	if spec == null:
		fill = Color(UiTokens.PAPER, 0.5)
	var box := UiStyle.box(fill, edge, 22, 8 if selected else (5 if carried else 3))
	for state in ["normal", "hover", "pressed", "disabled"]:
		add_theme_stylebox_override(state, box)
	queue_redraw()


func _draw() -> void:
	var font := UiStyle.font(UiTokens.UI_FONT, 700)
	if spec == null:
		draw_string(font, Vector2(0, 62), "Empty", HORIZONTAL_ALIGNMENT_CENTER, size.x, 20, UiTokens.INK_SOFT)
		return
	var ink := UiTokens.INK if not faded else Color(UiTokens.INK, 0.45)
	ArrowheadSlot.draw_icon(self, Vector2(size.x / 2.0 - 6, 50), spec, faded)
	draw_string(font, Vector2(0, 88), spec.display_name, HORIZONTAL_ALIGNMENT_CENTER, size.x, 17, ink)
	if not note.is_empty():
		draw_string(font, Vector2(0, 104), note, HORIZONTAL_ALIGNMENT_CENTER, size.x, 14, UiTokens.RED_DARK if faded else UiTokens.INK_SOFT)
	if not badge.is_empty():
		var at := Vector2(size.x - 22, 22)
		draw_circle(at, 15.0, UiTokens.BRASS)
		draw_string(font, at + Vector2(-15, 7), badge, HORIZONTAL_ALIGNMENT_CENTER, 30, 20, UiTokens.INK)
	if helps:
		# A teal tick in the top-left corner: this arrow counters something in the level.
		var at := Vector2(22, 22)
		draw_circle(at, 15.0, UiTokens.TEAL)
		draw_polyline(PackedVector2Array([at + Vector2(-7, 0), at + Vector2(-2, 6), at + Vector2(8, -6)]), UiTokens.PAPER_SOFT, 3.5)
