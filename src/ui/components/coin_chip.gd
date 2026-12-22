class_name CoinChip
extends PanelContainer
## The coin balance, a read-only chip with no "+" button (the fair-play rules:
## coins are earned by playing). Shown on every screen where the player can spend.

var label: Label


func _init() -> void:
	name = "CoinChip"
	var box := UiStyle.box(UiTokens.BRASS, UiTokens.WALNUT, 28, 4)
	box.content_margin_top = 10
	box.content_margin_bottom = 10
	box.content_margin_left = 28
	box.content_margin_right = 28
	add_theme_stylebox_override("panel", box)
	label = UiStyle.label("", UiTokens.TEXT_HEADING, UiTokens.INK, true, 800)
	add_child(label)


func show_coins(coins: int) -> void:
	label.text = ShopModel.coins_text(coins)
