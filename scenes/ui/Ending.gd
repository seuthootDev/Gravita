extends Control

## 엔딩: 마지막 칸(GameState.SLOT_COUNT) 클리어 후. "ALL CLEAR" + "별 n / 칸 수" + 메뉴로.


func _ready() -> void:
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 22)
	center.add_child(v)

	var logo := UiKit.icon(preload("res://assets/svg/ui/logo.svg"), 0)
	logo.custom_minimum_size = Vector2(480, 120)
	v.add_child(logo)
	v.add_child(UiKit.label("ALL CLEAR", 56, UiKit.C_GOAL, true))
	v.add_child(UiKit.label("모든 궤도를 정복했습니다", 20, UiKit.C_HULL, true))

	var total := HBoxContainer.new()
	total.alignment = BoxContainer.ALIGNMENT_CENTER
	total.add_theme_constant_override("separation", 10)
	total.add_child(UiKit.icon(UiKit.TEX_STAR_ON, 40))
	total.add_child(UiKit.label("별 %d / %d" % [GameState.total_stars(), GameState.SLOT_COUNT], 30, UiKit.C_HULL))
	v.add_child(total)

	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(row)
	var b := UiKit.button("메뉴로", GameState.goto_menu, Vector2(180, 46))
	row.add_child(b)
	b.grab_focus()
