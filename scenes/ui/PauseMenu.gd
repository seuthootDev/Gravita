class_name PauseMenu
extends CanvasLayer

## 스테이지 안 메뉴(사람 2026-12-31): Esc 또는 "Esc 메뉴" → 판이 멈추고 이어하기·다시 시작·설정·스테이지 선택.
## 트리를 멈추므로(물리 프레임이 안 돈다) 이어서 하면 멈춘 그 프레임부터 똑같이 이어진다. Esc = 이어하기.

const SETTINGS := preload("res://scenes/ui/Settings.tscn")
const BTN := Vector2(260, 44)

var _stage: Node
var _hud: CanvasLayer
var _box: Control
var _settings: Control
var _settings_btn: Button
var _focus_before: Control


static func open(stage: Node) -> void:
	if stage.get_tree().paused or stage.has_node("PauseMenu"):
		return
	var m := PauseMenu.new()
	m.name = "PauseMenu"
	m._stage = stage
	stage.add_child(m)


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	_hud = _stage.get_node_or_null("HUD")
	_focus_before = get_viewport().gui_get_focus_owner()
	get_tree().paused = true
	Audio.thrust(false)  # 멈춘 동안 StageAudio가 안 돈다(이어 하면 다음 프레임에 다시 켠다)
	Audio.zones_off()
	_box = Control.new()
	add_child(_box)
	_box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var dim := ColorRect.new()
	dim.color = Color(UiKit.C_BG, 0.6)
	_box.add_child(dim)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center := CenterContainer.new()
	_box.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var pc := PanelContainer.new()
	pc.add_theme_stylebox_override("panel", UiKit.panel_box(22))
	center.add_child(pc)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	pc.add_child(v)
	v.add_child(UiKit.label(tr("UI_MENU"), 26, UiKit.C_TEXT, true))
	var first := UiKit.button(tr("UI_CONTINUE"), close, BTN, true)
	_settings_btn = UiKit.button(tr("UI_SETTINGS"), _open_settings, BTN)
	var btns: Array[Button] = [first, UiKit.button(tr("UI_RESTART_BIG"), GameState.restart_stage, BTN), _settings_btn,
		UiKit.button(tr("UI_STAGE_SELECT"), GameState.goto_stage_select, BTN)]
	for b in btns:
		v.add_child(b)
	# 방향키가 뒤에 깔린 HUD 버튼으로 새지 않게 이 넷 안에서만 돈다.
	for i in btns.size():
		btns[i].focus_neighbor_top = btns[i].get_path_to(btns[i - 1])
		btns[i].focus_neighbor_bottom = btns[i].get_path_to(btns[(i + 1) % btns.size()])
		btns[i].focus_previous = btns[i].focus_neighbor_top
		btns[i].focus_next = btns[i].focus_neighbor_bottom
		btns[i].focus_neighbor_left = ^"."
		btns[i].focus_neighbor_right = ^"."
	Audio.grab_quietly(first)


func close() -> void:
	get_tree().paused = false
	if is_instance_valid(_focus_before) and _focus_before.is_visible_in_tree():
		Audio.grab_quietly(_focus_before)
	queue_free()


## 다시 시작·스테이지 선택으로 나갈 때도 멈춤을 푼다.
func _exit_tree() -> void:
	get_tree().paused = false


func _open_settings() -> void:
	_box.visible = false
	if _hud:
		_hud.visible = false
	_settings = SETTINGS.instantiate()
	_settings.in_stage = true
	_settings.closed.connect(_close_settings)
	add_child(_settings)


func _close_settings() -> void:
	_settings.queue_free()
	_settings = null
	_box.visible = true
	if _hud:
		_hud.visible = true
		_hud.refresh_keys()
	Audio.grab_quietly(_settings_btn)


func _unhandled_input(event: InputEvent) -> void:
	if _settings == null and event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		close()
