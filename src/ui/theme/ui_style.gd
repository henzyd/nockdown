class_name UiStyle
extends RefCounted
## Builds fonts, boxes and buttons from UiTokens, so screens stay short.

static var _fonts := {}


## A weight of a variable font (100–900), cached.
static func font(path: String, weight: int) -> Font:
	var key := "%s@%d" % [path, weight]
	if not _fonts.has(key):
		var variation := FontVariation.new()
		variation.base_font = load(path) as FontFile
		var ts := TextServerManager.get_primary_interface()
		variation.variation_opentype = {ts.name_to_tag("wght"): weight}
		_fonts[key] = variation
	return _fonts[key]


static func label(text: String, size: int, color := UiTokens.INK, display := false, weight := 500) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(UiTokens.DISPLAY_FONT if display else UiTokens.UI_FONT, weight))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


static func box(fill: Color, edge: Color, radius := UiTokens.RADIUS, border := UiTokens.BORDER) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = edge
	s.set_border_width_all(border)
	s.set_corner_radius_all(radius)
	s.content_margin_left = 40
	s.content_margin_right = 40
	s.content_margin_top = 16
	s.content_margin_bottom = 16
	return s


## A big rounded button; primary is filled teal, secondary is paper.
static func button(text: String, primary := true) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(320, UiTokens.TOUCH_MIN)
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_override("font", font(UiTokens.UI_FONT, 700))
	b.add_theme_font_size_override("font_size", UiTokens.TEXT_HEADING)
	var fill := UiTokens.TEAL if primary else UiTokens.PAPER_SOFT
	var edge := UiTokens.TEAL_DARK if primary else UiTokens.WALNUT
	var text_color := UiTokens.PAPER_SOFT if primary else UiTokens.INK
	b.add_theme_stylebox_override("normal", box(fill, edge))
	b.add_theme_stylebox_override("hover", box(fill.lightened(0.08), edge))
	b.add_theme_stylebox_override("pressed", box(fill.darkened(0.15), edge))
	for state in ["font_color", "font_hover_color", "font_pressed_color"]:
		b.add_theme_color_override(state, text_color)
	return b
