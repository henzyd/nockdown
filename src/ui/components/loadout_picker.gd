class_name LoadoutPicker
extends VBoxContainer
## The before-level loadout picker (approved design: Special arrows board, "Before a stage:
## pick three"). Top: Blunt plus the three carried slots, laid out like the in-level selector.
## Below: every special as a tile in a grid, with a teal tick on the ones that counter this
## level. Tap a slot to choose it, tap an owned arrow to put it there (tap the chosen slot
## again to take its arrow out); for-sale arrows open the shop, locked ones say when they
## arrive. **Suggest** fills the slots with LoadoutModel.suggest. A teaching level that names
## its own arrows shows them read-only. Rules live in LoadoutModel and PlayerBuild.

signal loadout_changed
signal shop_requested

const GAP := 12
const COLUMNS := 5

var progress: PlayerProgress
var tags := PackedStringArray()
## True when the level file names its own arrows (a teaching level): nothing to pick.
var teaching := false
## The specials a teaching level hands out (Blunt is always there).
var fixed: Array[StringName] = []
var selected_slot := 0
var info_label: Label
var slots: Array[LoadoutTile] = []
var tiles: Dictionary = {}  # StringName -> LoadoutTile
var _blunt: LoadoutTile
## The slot the player tapped last, so a second tap on it (and only then) takes its arrow out.
var _armed_slot := -1


func _init(p_progress: PlayerProgress, p_tags: PackedStringArray, p_fixed: Array[StringName] = []) -> void:
	progress = p_progress
	tags = p_tags
	fixed.assign(p_fixed.filter(func(id: StringName) -> bool: return id != &"blunt"))
	teaching = not p_fixed.is_empty()
	name = "LoadoutPicker"
	add_theme_constant_override("separation", GAP)
	selected_slot = LoadoutModel.target_slot(progress.build, tags)
	_build()
	refresh()


func _build() -> void:
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 16)
	var title := UiStyle.label("This level hands you" if teaching else "Arrows for this level",
			UiTokens.TEXT_HEADING, UiTokens.INK, true, 800)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	title.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(title)
	if not teaching:
		var suggest := UiStyle.button("Suggest", false)
		suggest.name = "SuggestButton"
		suggest.custom_minimum_size = Vector2(220, UiTokens.TOUCH_MIN)
		suggest.add_theme_font_size_override("font_size", UiTokens.TEXT_BODY)
		suggest.button_down.connect(Audio.ui_tap)
		suggest.pressed.connect(apply_suggestion)
		head.add_child(suggest)
	add_child(head)

	var row := HBoxContainer.new()
	row.name = "Slots"
	row.add_theme_constant_override("separation", GAP)
	_blunt = LoadoutTile.new()
	_blunt.name = "SlotBlunt"
	_blunt.disabled = true  # always carried: nothing to choose
	row.add_child(_blunt)
	var count := fixed.size() if teaching else ArrowheadSet.MAX_SPECIALS
	for i in count:
		var slot := LoadoutTile.new()
		slot.name = "Slot%d" % i
		slot.button_down.connect(Audio.ui_tap)
		slot.pressed.connect(press_slot.bind(i))
		if teaching:
			slot.disabled = true
		row.add_child(slot)
		slots.append(slot)
	add_child(row)

	info_label = UiStyle.label("", UiTokens.TEXT_SMALL, UiTokens.INK)
	info_label.name = "LoadoutInfo"
	info_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	info_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info_label.custom_minimum_size = Vector2(COLUMNS * (LoadoutTile.SIZE.x + GAP) - GAP, 64)
	add_child(info_label)
	if teaching:
		info_label.text = ("A teaching level: Blunt only. You pick your own arrows once the Workshop is done."
				if fixed.is_empty() else "A teaching level: you carry these here. You pick your own arrows once the Workshop is done.")
		return
	info_label.text = "Tap a slot, then an arrow to carry in it. A tick means it counters something here."

	var grid := GridContainer.new()
	grid.name = "Trunk"
	grid.columns = COLUMNS
	grid.add_theme_constant_override("h_separation", GAP)
	grid.add_theme_constant_override("v_separation", GAP)
	for spec in progress.build.specials.specials:
		var tile := LoadoutTile.new()
		tile.name = "Tile_%s" % spec.id
		tile.button_down.connect(Audio.ui_tap)
		tile.pressed.connect(press_tile.bind(spec.id))
		grid.add_child(tile)
		tiles[spec.id] = tile
	add_child(grid)


## Restyles every slot and tile from the build. Nothing is freed, so it is safe from a press.
func refresh() -> void:
	var build := progress.build
	_blunt.show_arrow(Config.arrowheads.find(&"blunt"), "∞")
	var carried: Array[StringName] = fixed if teaching else build.equipped
	for i in slots.size():
		var spec: ArrowheadSpec = Config.arrowheads.find(carried[i]) if i < carried.size() else null
		var uses := ""
		var helps := false
		if spec != null:
			var t := LoadoutModel.tile(build, spec.id, tags, progress.reached_level())
			uses = str(int(t.uses))
			helps = bool(t.helps)
		slots[i].show_arrow(spec, uses, "", helps, false, not teaching and i == selected_slot)
	for id: StringName in tiles:
		var t := LoadoutModel.tile(build, id, tags, progress.reached_level())
		var spec := Config.arrowheads.find(id)
		match int(t.state):
			LoadoutModel.State.CARRIED:
				tiles[id].show_arrow(spec, str(int(t.uses)), "Carried", bool(t.helps), false, false, true)
			LoadoutModel.State.OWNED:
				tiles[id].show_arrow(spec, str(int(t.uses)), "", bool(t.helps))
			LoadoutModel.State.FOR_SALE:
				tiles[id].show_arrow(spec, "", ShopModel.number(int(t.price)), bool(t.helps), true)
			LoadoutModel.State.LOCKED:
				tiles[id].show_arrow(spec, "", "Level %d" % int(t.unlock_level), false, true)


func press_slot(index: int) -> void:
	var build := progress.build
	if index == _armed_slot and index < build.equipped.size():
		var out := build.equipped[index]
		build.unequip(out)
		selected_slot = LoadoutModel.target_slot(build, tags)
		_armed_slot = -1
		_say("%s goes back in the trunk." % _name(out))
		loadout_changed.emit()
	else:
		selected_slot = index
		_armed_slot = index
		if index < build.equipped.size():
			_say("%s Tap it again to take it out, or tap an arrow below to swap." % _tile_info(build.equipped[index]))
		else:
			_say("An empty slot: tap an arrow below to carry it.")
	refresh()


func press_tile(id: StringName) -> void:
	var build := progress.build
	var t := LoadoutModel.tile(build, id, tags, progress.reached_level())
	_armed_slot = -1
	match int(t.state):
		LoadoutModel.State.OWNED:
			var replaced: StringName = build.equipped[selected_slot] if selected_slot < build.equipped.size() else &""
			build.equip_at(id, mini(selected_slot, build.equipped.size()))
			selected_slot = LoadoutModel.target_slot(build, tags)
			var swap := "" if replaced == &"" else " It replaces %s." % _name(replaced)
			_say("Carrying %s.%s %s" % [t.name, swap, "Good here against %s." % t.targets if bool(t.helps) else ""])
			loadout_changed.emit()
		LoadoutModel.State.CARRIED:
			build.unequip(id)
			selected_slot = LoadoutModel.target_slot(build, tags)
			_say("%s goes back in the trunk." % t.name)
			loadout_changed.emit()
		LoadoutModel.State.FOR_SALE:
			_say(LoadoutModel.info(t))
			shop_requested.emit()
		_:
			_say(LoadoutModel.info(t))
	refresh()


## Carries the suggested three (LoadoutModel.suggest).
func apply_suggestion() -> void:
	var build := progress.build
	var before := build.equipped.duplicate()
	_armed_slot = -1
	build.set_loadout(LoadoutModel.suggest(build, tags))
	selected_slot = LoadoutModel.target_slot(build, tags)
	if build.equipped == before:
		_say("Your arrows already suit this level." if build.specials.matches(build.equipped, tags) > 0
				else "None of your arrows counter this level; the shop has more.")
	else:
		_say("Suggested for this level: %s." % ", ".join(PackedStringArray(build.equipped.map(_name))))
		loadout_changed.emit()
	refresh()


func _tile_info(id: StringName) -> String:
	return LoadoutModel.info(LoadoutModel.tile(progress.build, id, tags, progress.reached_level()))


func _name(id: StringName) -> String:
	var head := Config.arrowheads.find(id)
	return head.display_name if head != null else str(id)


func _say(text: String) -> void:
	info_label.text = text.strip_edges()
