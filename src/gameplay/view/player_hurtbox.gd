class_name PlayerHurtbox
extends Area2D
## Catches enemy arrows that reach the player figure. The player is drawn
## by the stage and never moves or falls (docs/GDD.md §3.2).

signal struck(arrow: Arrow)

## The hurtbox relative to the bow: the drawn head and body.
const OFFSET := Rect2(-56, -64, 52, 128)


## Global rectangle of the hurtbox for a bow position.
static func rect_for(bow: Vector2) -> Rect2:
	return Rect2(bow + OFFSET.position, OFFSET.size)


## Where enemy archers aim.
static func target_for(bow: Vector2) -> Vector2:
	return rect_for(bow).get_center()


func _init(bow: Vector2) -> void:
	collision_layer = PhysicsLayers.PLAYER
	collision_mask = PhysicsLayers.ENEMY_ARROWS
	monitorable = false
	var rect := rect_for(bow)
	position = rect.get_center()
	var shape := RectangleShape2D.new()
	shape.size = rect.size
	var col := CollisionShape2D.new()
	col.shape = shape
	add_child(col)
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node) -> void:
	if body is Arrow and (body as Arrow).from_enemy and not (body as Arrow).spent:
		(body as Arrow).spent = true
		struck.emit(body)
