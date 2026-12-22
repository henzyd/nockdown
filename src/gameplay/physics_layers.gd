class_name PhysicsLayers
extends RefCounted
## Collision layer bits (named in project.godot [layer_names]).
## Two bodies collide when either one's mask includes the other's layer.

const WORLD := 1  # tabletop, perches, shelves
const PROPS := 2  # crates
const ENEMIES := 4
const PLAYER_ARROWS := 8
const ENEMY_ARROWS := 16  # pass through enemies; clash with player arrows
const PLAYER := 32  # the player's hurtbox (an Area2D)

const PROP_MASK := WORLD | PROPS | ENEMIES | PLAYER_ARROWS | ENEMY_ARROWS
const ENEMY_MASK := WORLD | PROPS | ENEMIES | PLAYER_ARROWS
const PLAYER_ARROW_MASK := WORLD | PROPS | ENEMIES | ENEMY_ARROWS
const ENEMY_ARROW_MASK := WORLD | PROPS | PLAYER_ARROWS
