class_name Fx
extends RefCounted
## One-shot hit effects as CPUParticles2D (CPU particles suit the
## Compatibility renderer and low-end phones). Each burst frees itself when
## done. Textures: Kenney Particle Pack (assets/textures/particles/), plus a
## code-made splinter.
##
## Budget (docs/ARCHITECTURE.md §5): bursts are small (6-14 particles) and
## short (under 0.8 s).

const DIRT := preload("res://assets/textures/particles/dirt_01.png")
const SMOKE := preload("res://assets/textures/particles/smoke_01.png")
const SPARK := preload("res://assets/textures/particles/spark_01.png")
const STAR := preload("res://assets/textures/particles/star_01.png")

const MAPLE := Color("#C98A4B")
const WALNUT := Color("#6B4226")
const PAPER := Color("#F3ECDF")
const BRASS := Color("#D9A441")
const RED := Color("#C8401F")

static var _splinter: Texture2D


## Wood chips flying back from an arrow hit, against the arrow's direction.
static func splinters(parent: Node, at: Vector2, direction: Vector2, color := MAPLE, amount := 8) -> CPUParticles2D:
	var p := _burst(parent, at, amount, 0.45, _splinter_texture())
	p.direction = -direction.normalized() if direction != Vector2.ZERO else Vector2.UP
	p.spread = 50.0
	p.initial_velocity_min = 180.0
	p.initial_velocity_max = 420.0
	p.gravity = Vector2(0, 1400)
	p.angular_velocity_min = -720.0
	p.angular_velocity_max = 720.0
	p.angle_min = 0.0
	p.angle_max = 360.0
	p.scale_amount_min = 0.8
	p.scale_amount_max = 1.4
	p.color = color
	return p


## A soft puff where something lands or a figure goes down.
static func dust(parent: Node, at: Vector2, amount := 10) -> CPUParticles2D:
	var p := _burst(parent, at, amount, 0.7, SMOKE)
	p.direction = Vector2.UP
	p.spread = 80.0
	p.initial_velocity_min = 40.0
	p.initial_velocity_max = 140.0
	p.gravity = Vector2(0, -30)
	p.scale_amount_min = 0.35
	p.scale_amount_max = 0.7
	p.color_ramp = _fade(Color(PAPER.darkened(0.15), 0.8))
	return p


## Bright sparks when an arrow glances off a shield.
static func sparks(parent: Node, at: Vector2, direction: Vector2) -> CPUParticles2D:
	var p := _burst(parent, at, 8, 0.3, SPARK)
	p.direction = -direction.normalized() if direction != Vector2.ZERO else Vector2.UP
	p.spread = 60.0
	p.initial_velocity_min = 250.0
	p.initial_velocity_max = 520.0
	p.gravity = Vector2(0, 900)
	p.scale_amount_min = 0.15
	p.scale_amount_max = 0.3
	p.color_ramp = _fade(BRASS)
	return p


## Crate breaking: a big burst of chips and dirt.
static func crate_burst(parent: Node, at: Vector2) -> void:
	splinters(parent, at, Vector2.DOWN, MAPLE, 14).spread = 180.0
	var d := _burst(parent, at, 6, 0.6, DIRT)
	d.spread = 180.0
	d.initial_velocity_min = 60.0
	d.initial_velocity_max = 200.0
	d.gravity = Vector2(0, 600)
	d.scale_amount_min = 0.2
	d.scale_amount_max = 0.4
	d.color_ramp = _fade(WALNUT)


## A twinkle for a head hit (and other good moments).
static func twinkle(parent: Node, at: Vector2) -> CPUParticles2D:
	var p := _burst(parent, at, 6, 0.5, STAR)
	p.spread = 180.0
	p.initial_velocity_min = 60.0
	p.initial_velocity_max = 160.0
	p.gravity = Vector2.ZERO
	p.scale_amount_min = 0.2
	p.scale_amount_max = 0.35
	p.color_ramp = _fade(BRASS)
	return p


## A soft feather puff where a Splitter splits.
static func puff(parent: Node, at: Vector2, color: Color) -> CPUParticles2D:
	var p := _burst(parent, at, 8, 0.4, SMOKE)
	p.spread = 180.0
	p.initial_velocity_min = 40.0
	p.initial_velocity_max = 120.0
	p.gravity = Vector2.ZERO
	p.scale_amount_min = 0.12
	p.scale_amount_max = 0.22
	p.color_ramp = _fade(Color(color, 0.7))
	return p


## Ink splashing across a face.
static func ink(parent: Node, at: Vector2) -> CPUParticles2D:
	var p := _burst(parent, at, 10, 0.5, DIRT)
	p.spread = 180.0
	p.initial_velocity_min = 30.0
	p.initial_velocity_max = 110.0
	p.gravity = Vector2(0, 500)
	p.scale_amount_min = 0.08
	p.scale_amount_max = 0.16
	p.color_ramp = _fade(Color("#2B3A67"))
	return p


## Popper: a ring of confetti out to `radius`.
static func confetti(parent: Node, at: Vector2, radius: float) -> CPUParticles2D:
	var p := _burst(parent, at, 18, 0.7, _splinter_texture())
	p.spread = 180.0
	p.initial_velocity_min = radius * 1.6
	p.initial_velocity_max = radius * 2.2
	p.gravity = Vector2(0, 600)
	p.damping_min = 200.0
	p.damping_max = 260.0
	p.angle_max = 360.0
	p.scale_amount_min = 0.5
	p.scale_amount_max = 0.8
	var colors := Gradient.new()
	colors.set_color(0, RED)
	colors.add_point(0.33, Color("#17706E"))
	colors.add_point(0.66, BRASS)
	colors.set_color(colors.get_point_count() - 1, Color("#2B3A67"))
	p.color_initial_ramp = colors
	return p


static func _burst(parent: Node, at: Vector2, amount: int, lifetime: float, texture: Texture2D) -> CPUParticles2D:
	var p := CPUParticles2D.new()
	p.one_shot = true
	p.emitting = false
	p.amount = amount
	p.lifetime = lifetime
	p.explosiveness = 1.0
	p.texture = texture
	p.global_position = at
	p.z_index = 10
	p.finished.connect(p.queue_free)
	parent.add_child(p)
	p.global_position = at
	p.emitting = true
	return p


static func _fade(color: Color) -> Gradient:
	var g := Gradient.new()
	g.set_color(0, color)
	g.set_color(1, Color(color, 0.0))
	return g


static func _splinter_texture() -> Texture2D:
	if _splinter == null:
		var img := Image.create(14, 4, false, Image.FORMAT_RGBA8)
		img.fill(Color.WHITE)
		_splinter = ImageTexture.create_from_image(img)
	return _splinter
