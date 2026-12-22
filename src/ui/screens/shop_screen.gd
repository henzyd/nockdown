class_name ShopScreen
extends CanvasLayer
## The shop: Gear, Heroes and Arrows tabs over the player's build
## (docs/PROGRESSION.md §2–§4). Everything goes through `progress.build`
## (PlayerBuild), so the rules, prices and saving are the tested ones; this
## screen only draws ShopModel's rows and calls the purchase methods.
## The coin balance is always on screen. Nothing is ever refused for lack of
## Power, and nothing here sells coins or shows ads (CLAUDE.md fair-play rules).

## Fired when the player leaves; `changed` says whether the build is different from when the shop opened.
signal closed(changed: bool)

enum Tab { GEAR, HEROES, ARROWS }

const TAB_NAMES := {Tab.GEAR: "Gear", Tab.HEROES: "Heroes", Tab.ARROWS: "Arrows"}

var progress: PlayerProgress
var tab: Tab = Tab.GEAR
var coin_chip: CoinChip
var status_label: Label
var _list: VBoxContainer
var _power_label: Label
var _tab_buttons: Dictionary = {}
var _snapshot: Dictionary


## Opens the shop over `parent` and returns it. Connect `closed` to react.
static func open(parent: Node, start_tab: Tab = Tab.GEAR, p_progress: PlayerProgress = null) -> ShopScreen:
	var shop := ShopScreen.new(p_progress, start_tab)
	parent.add_child(shop)
	return shop


func _init(p_progress: PlayerProgress = null, start_tab: Tab = Tab.GEAR) -> void:
	progress = p_progress if p_progress != null else SaveService.progress
	tab = start_tab
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS  # it opens over the paused briefing
	_snapshot = progress.build.to_dict()
	_build()
	progress.build.changed.connect(_refresh_header)
	show_tab(tab)


func _exit_tree() -> void:
	if progress.build.changed.is_connected(_refresh_header):
		progress.build.changed.disconnect(_refresh_header)


func _build() -> void:
	var scrim := ColorRect.new()
	scrim.color = UiTokens.SCRIM
	scrim.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(scrim)
	var card := PanelContainer.new()
	card.set_anchors_preset(Control.PRESET_FULL_RECT)
	card.offset_left = 72.0
	card.offset_right = -72.0
	card.offset_top = 36.0
	card.offset_bottom = -36.0
	var card_box := UiStyle.box(UiTokens.PAPER, UiTokens.WALNUT, 28, 6)
	card_box.set_content_margin_all(28)
	card.add_theme_stylebox_override("panel", card_box)
	add_child(card)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 14)
	card.add_child(column)
	column.add_child(_header())
	column.add_child(_tab_row())
	var scroll := ScrollContainer.new()
	scroll.name = "Scroll"
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	column.add_child(scroll)
	_list = VBoxContainer.new()
	_list.name = "List"
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 12)
	scroll.add_child(_list)
	status_label = UiStyle.label("", UiTokens.TEXT_BODY, UiTokens.INK)
	status_label.name = "Status"
	status_label.custom_minimum_size.y = 40
	column.add_child(status_label)


func _header() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 24)
	var title := UiStyle.label("Shop", UiTokens.TEXT_TITLE - 16, UiTokens.INK, true, 800)
	row.add_child(title)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(spacer)
	_power_label = UiStyle.label("", UiTokens.TEXT_BODY, UiTokens.INK_SOFT, false, 700)
	_power_label.name = "PowerLabel"
	row.add_child(_power_label)
	coin_chip = CoinChip.new()
	row.add_child(coin_chip)
	var back := UiStyle.button("Back", false)
	back.name = "CloseButton"
	back.custom_minimum_size = Vector2(220, UiTokens.TOUCH_MIN)
	back.button_down.connect(Audio.ui_tap)
	back.pressed.connect(close)
	row.add_child(back)
	return row


func _tab_row() -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	for t: Tab in TAB_NAMES:
		var button := UiStyle.button(TAB_NAMES[t], false)
		button.name = "Tab" + TAB_NAMES[t]
		button.custom_minimum_size = Vector2(300, UiTokens.TOUCH_MIN)
		button.button_down.connect(Audio.ui_tap)
		button.pressed.connect(show_tab.bind(t))
		row.add_child(button)
		_tab_buttons[t] = button
	return row


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()


func close() -> void:
	closed.emit(progress.build.to_dict() != _snapshot)
	queue_free()


## Switches tab and redraws it.
func show_tab(new_tab: Tab) -> void:
	tab = new_tab
	for t: Tab in _tab_buttons:
		_style_tab(_tab_buttons[t], t == tab)
	_refresh()


func _style_tab(button: Button, selected: bool) -> void:
	var fill := UiTokens.TEAL if selected else UiTokens.PAPER_SOFT
	var edge := UiTokens.TEAL_DARK if selected else UiTokens.WALNUT
	var text := UiTokens.PAPER_SOFT if selected else UiTokens.INK
	for state in ["normal", "hover", "pressed"]:
		button.add_theme_stylebox_override(state, UiStyle.box(fill, edge))
	for state in ["font_color", "font_hover_color", "font_pressed_color"]:
		button.add_theme_color_override(state, text)


func _refresh() -> void:
	_refresh_header()
	for child in _list.get_children():
		_list.remove_child(child)
		child.queue_free()
	match tab:
		Tab.GEAR:
			_fill_gear()
		Tab.HEROES:
			_fill_heroes()
		Tab.ARROWS:
			_fill_arrows()


func _refresh_header() -> void:
	var build := progress.build
	coin_chip.show_coins(build.coins)
	_power_label.text = "Power %d" % roundi(build.power())


func _say(text: String) -> void:
	status_label.text = text


## --- Gear -------------------------------------------------------------------

func _fill_gear() -> void:
	for row in ShopModel.gear_rows(progress.build):
		var item := ShopRow.new(row.name, "Tier %d of %d" % [row.tier, row.tier_cap])
		item.name = "Row" + str(row.name)
		item.add_line(str(row.blurb))
		if row.maxed:
			item.add_line("Fully upgraded.", UiTokens.TEAL_DARK)
			item.set_action("Maxed", false, false)
		else:
			item.add_line("Next tier: %s" % row.change, UiTokens.INK)
			item.add_line("+%d Power" % roundi(float(row.power_gain)), UiTokens.TEAL_DARK)
			item.set_action("Buy · %s" % ShopModel.number(int(row.price)), bool(row.affordable))
			item.action_pressed.connect(_buy_gear.bind(row))
		_list.add_child(item)


func _buy_gear(row: Dictionary) -> void:
	var build := progress.build
	var result := build.upgrade_quiver() if row.kind == "quiver" else build.upgrade_gear(int(row.id) as Gear.Slot)
	var what := "%s tier %d" % [row.name, int(row.tier) + 1]
	_say(ShopModel.outcome_text(result, what, int(row.price), build.coins))
	_refresh()


## --- Heroes -----------------------------------------------------------------

func _fill_heroes() -> void:
	# PLACEHOLDER: no hero portraits in the game yet (art is on the canvas and tools/art/heroes.py);
	# rows are text only until the hat parts are exported. Tracked in docs/ROADMAP.md.
	for row in ShopModel.hero_rows(progress.build):
		var tag := "Active" if row.active else ("Owned" if row.owned else "")
		var item := ShopRow.new(row.name, tag, row.active)
		item.name = "Row" + str(row.name)
		item.add_line(str(row.look))
		item.add_line(str(row.bonuses), UiTokens.INK)
		if not row.owned:
			item.add_line("“%s”" % row.blurb)
		if row.active:
			item.set_action("Active", false, false)
		elif row.owned:
			item.set_action("Select", true)
			item.action_pressed.connect(_select_hero.bind(row))
		else:
			item.set_action("Buy · %s" % ShopModel.number(int(row.price)), bool(row.affordable))
			item.action_pressed.connect(_buy_hero.bind(row))
		_list.add_child(item)


func _buy_hero(row: Dictionary) -> void:
	var build := progress.build
	var result := build.buy_hero(StringName(row.id))
	_say(ShopModel.outcome_text(result, str(row.name), int(row.price), build.coins))
	_refresh()


func _select_hero(row: Dictionary) -> void:
	if progress.build.select_hero(StringName(row.id)):
		_say("%s is your archer now." % row.name)
	_refresh()


## --- Arrows -----------------------------------------------------------------

func _fill_arrows() -> void:
	var build := progress.build
	var intro := UiStyle.label("Carrying %d of %d special arrows. Blunt is always carried, free and unlimited. Uses refill every level."
			% [build.equipped.size(), ArrowheadSet.MAX_SPECIALS], UiTokens.TEXT_SMALL, UiTokens.INK_SOFT)
	intro.name = "ArrowsIntro"
	intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_list.add_child(intro)
	for row in ShopModel.arrow_rows(build, progress.reached_level()):
		var tag := "Carried" if row.equipped else ("Owned" if row.owned else "")
		var item := ShopRow.new(row.name, tag, row.equipped)
		item.name = "Row" + str(row.name)
		item.add_line("Good against: %s" % row.counters, UiTokens.INK)
		var uses := "unlimited" if int(row.uses) < 0 else "%d per level" % int(row.uses)
		item.add_line("%s   ·   Uses: %s" % [row.blurb, uses])
		if row.owned:
			item.set_action("Unequip" if row.equipped else "Equip", not row.equipped)
			item.action_pressed.connect(_toggle_equip.bind(row))
		elif row.locked:
			item.add_line("Unlocks at level %d" % int(row.unlock_level), UiTokens.RED_DARK)
			item.set_action("Level %d" % int(row.unlock_level), false, false)
		else:
			item.set_action("Buy · %s" % ShopModel.number(int(row.price)), bool(row.affordable))
			item.action_pressed.connect(_buy_arrow.bind(row))
		_list.add_child(item)


func _buy_arrow(row: Dictionary) -> void:
	var build := progress.build
	var result := build.buy_special(StringName(row.id), progress.reached_level())
	_say(ShopModel.outcome_text(result, "%s arrow" % row.name, int(row.price), build.coins))
	_refresh()


func _toggle_equip(row: Dictionary) -> void:
	var build := progress.build
	var id := StringName(row.id)
	if build.equipped.has(id):
		build.unequip(id)
		_say("%s stays in the trunk." % row.name)
	else:
		var dropped := ""
		if build.equipped.size() >= ArrowheadSet.MAX_SPECIALS:
			dropped = " It replaces %s." % _arrow_name(build.equipped[0])
		if build.equip(id):
			_say("Carrying %s.%s" % [row.name, dropped])
	_refresh()


func _arrow_name(id: StringName) -> String:
	var head := Config.arrowheads.find(id)
	return head.display_name if head != null else str(id)
