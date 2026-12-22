class_name StarIcon
extends Control
## A five-point star: brass when earned, an outline when not.

var earned := false:
	set(value):
		earned = value
		queue_redraw()


func _init(p_earned := false, p_size := 120.0) -> void:
	earned = p_earned
	custom_minimum_size = Vector2(p_size, p_size)
	pivot_offset = custom_minimum_size / 2.0


func _draw() -> void:
	var c := size / 2.0
	var outer := minf(size.x, size.y) * 0.48
	var points := PackedVector2Array()
	for i in 10:
		var r := outer if i % 2 == 0 else outer * 0.45
		var a := -PI / 2.0 + i * PI / 5.0
		points.append(c + Vector2(cos(a), sin(a)) * r)
	if earned:
		draw_colored_polygon(points, UiTokens.BRASS)
	else:
		draw_colored_polygon(points, Color(UiTokens.INK, 0.08))
	points.append(points[0])
	draw_polyline(points, UiTokens.WALNUT if earned else Color(UiTokens.INK, 0.35), 5.0, true)
