class_name RoundIconButton
extends Button
## A round ink button with a drawn icon: the in-level pause button and the hub's settings
## button (approved design: Screens board). Full touch size (48 dp).

enum Icon { PAUSE, GEAR }

var icon_kind: Icon = Icon.PAUSE


func _init(p_icon: Icon, label_text: String) -> void:
	icon_kind = p_icon
	tooltip_text = label_text
	custom_minimum_size = Vector2(UiTokens.TOUCH_MIN, UiTokens.TOUCH_MIN)
	focus_mode = Control.FOCUS_NONE
	for state in ["normal", "hover", "pressed", "disabled", "focus"]:
		add_theme_stylebox_override(state, StyleBoxEmpty.new())
	for sig: Signal in [button_down, button_up, mouse_entered, mouse_exited]:
		sig.connect(queue_redraw)


func _draw() -> void:
	var c := size / 2.0
	var r := minf(size.x, size.y) / 2.0
	var fill := UiTokens.INK
	if is_pressed() or button_pressed:
		fill = fill.darkened(0.3)
	elif is_hovered():
		fill = fill.lightened(0.12)
	draw_circle(c, r, fill)
	var ink := UiTokens.PAPER
	match icon_kind:
		Icon.PAUSE:
			var bar := Vector2(r * 0.2, r * 0.8)
			draw_rect(Rect2(c + Vector2(-r * 0.32, -bar.y / 2.0), bar), ink)
			draw_rect(Rect2(c + Vector2(r * 0.12, -bar.y / 2.0), bar), ink)
		Icon.GEAR:  # a cog: a solid wheel with eight square teeth and a hole
			for i in 8:
				var dir := Vector2.from_angle(i * TAU / 8.0)
				draw_line(c + dir * r * 0.3, c + dir * r * 0.58, ink, r * 0.2)
			draw_circle(c, r * 0.42, ink)
			draw_circle(c, r * 0.17, fill)
