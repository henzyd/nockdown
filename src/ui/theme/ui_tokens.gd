class_name UiTokens
extends RefCounted
## Nockdown design tokens (docs/GDD.md §7 and the design canvas "Look" board).
## Sizes are in base-viewport pixels (1920x1080 landscape).

const PAPER := Color("#F3ECDF")
const PAPER_SOFT := Color("#FBF7F0")
const INK := Color("#1E2230")
const INK_SOFT := Color("#5A5F6E")
const MAPLE := Color("#C98A4B")
const WALNUT := Color("#6B4226")
const RED := Color("#C8401F")
const RED_DARK := Color("#9A2F15")
const TEAL := Color("#17706E")
const TEAL_DARK := Color("#0F5352")
const BRASS := Color("#D9A441")
const NIGHT := Color("#2B3A67")
const SCRIM := Color(0.118, 0.133, 0.188, 0.55)

const DISPLAY_FONT := "res://assets/fonts/bricolage_grotesque_variable.ttf"
const UI_FONT := "res://assets/fonts/inter_variable.ttf"

const RADIUS := 20
const BORDER := 4
## Smallest touch target: 48 dp at a typical phone's scale is ~110 px here.
const TOUCH_MIN := 110.0
const TEXT_TITLE := 72
const TEXT_HEADING := 36
const TEXT_BODY := 28
const TEXT_SMALL := 22
