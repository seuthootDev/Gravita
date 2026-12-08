extends Control

## 엔딩: 마지막 칸(GameState.SLOT_COUNT) 클리어 후. 홈과 같은 천문대 바탕 + ALL CLEAR + 별 n / 칸 수 + 메뉴로(UI 개편 설계 4절).


func _ready() -> void:
	var bg := ObsBackdrop.new()
	bg.rings_center = Vector2(0.5, 0.5)
	bg.rings = PackedFloat32Array([120.0, 200.0, 290.0])
	bg.axes = true
	add_child(bg)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var v := VBoxContainer.new()
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_theme_constant_override("separation", 14)
	center.add_child(v)

	var cap := UiKit.caps_label("OBSERVATION LOG · COMPLETE", 11, UiKit.C_PERI)
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(cap)
	var t := UiKit.title_label("A L L   C L E A R", 52)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	v.add_child(UiKit.label("모든 궤도를 정복했습니다", 17, UiKit.C_MUTED, true))
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 10)
	v.add_child(gap)
	v.add_child(UiKit.mono_label("★ %d / %d" % [GameState.total_stars(), GameState.SLOT_COUNT], 22, UiKit.C_PEACH, true))
	var gap2 := Control.new()
	gap2.custom_minimum_size = Vector2(0, 16)
	v.add_child(gap2)

	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	v.add_child(row)
	var b := UiKit.button("메뉴로", GameState.goto_menu, Vector2(180, 44), true)
	row.add_child(b)
	b.grab_focus()
