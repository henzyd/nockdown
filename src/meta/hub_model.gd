class_name HubModel
extends RefCounted
## What the hub says (approved design: Screens board, "Hub"; docs/GDD.md). Pure: no Nodes.
## Play always opens the next level the player has reached; the side modes are shown but
## greyed out until they are built (docs/ROADMAP.md M2).

## The side modes, in the order the hub shows them. None is built yet: each tile also says
## COMING_SOON.
const SIDE_MODES := [
	{"id": &"gauntlet", "name": "Gauntlet", "note": "Endless waves"},
	{"id": &"daily", "name": "Daily trick shot", "note": "A new shot each day"},
	{"id": &"duel", "name": "Duel", "note": "Two players, one phone"},
]
const COMING_SOON := "Coming soon"


## The level Play opens: the one after the highest cleared.
static func next_level(progress: PlayerProgress) -> int:
	return progress.reached_level()


## The small line over Play: where the level is and its name. The Workshop's hand-made
## levels count up to the last one; generated levels just give their number.
static func play_kicker(level: int, stage_name: String, authored := LevelCatalog.authored_count()) -> String:
	var where := "Workshop · level %d of %d" % [level, authored] if level <= authored else "Level %d" % level
	return where if stage_name.is_empty() else "%s · %s" % [where, stage_name]


## The active hero's name, under the archer on the left.
static func hero_name(build: PlayerBuild) -> String:
	var spec := build.heroes.find(build.hero)
	return spec.display_name if spec != null else "Your archer"
