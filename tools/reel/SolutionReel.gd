extends Node

## 해답 영상(사람 요청 2026-12-08): 시작 화면 · 스테이지 선택 도입 뒤 Stage 1~30을 저장된 해법으로 차례로 재생한다. 별 해법이 있으면 별 해법.
## 녹화: Godot --write-movie <out.avi> --fixed-fps 60 res://tools/reel/SolutionReel.tscn (끝나면 스스로 종료).

const CARD_FRAMES := 75
const HOLD_FRAMES := 70
const MAX_FRAMES := 7200

var _card: CanvasLayer


func _ready() -> void:
	await _show_intro()
	GameState.replay_mode = true
	for entry in GameState.STAGES:
		var idx := GameState.stage_index(entry.id)
		await _show_card(idx)
		await _run(entry.path)
	await _show_end()
	GameState.replay_mode = false
	get_tree().quit()


## 도입: 시작 화면 → 스테이지 선택(칸을 몇 개 옮겨 다니고 페이지 넘김).
func _show_intro() -> void:
	var home: Control = load("res://scenes/startScreen/StartScreen.tscn").instantiate()
	add_child(home)
	await _wait(240)
	home.queue_free()
	await get_tree().process_frame
	var sel: Control = load("res://scenes/ui/StageSelect.tscn").instantiate()
	add_child(sel)
	await get_tree().process_frame
	sel.set_page(0, 0)
	for i in [0, 1, 2, 3, 4, 9]:
		sel._cells[i].grab_focus()
		await _wait(45)
	sel.set_page(sel._page_of(10), 10)
	for i in [10, 11, 12]:
		sel._cells[i].grab_focus()
		await _wait(45)
	sel.set_page(sel._page_of(20), 20)
	for i in [20, 21, 22]:
		sel._cells[i].grab_focus()
		await _wait(45)
	sel.set_page(0, 0)
	await _wait(60)
	sel.queue_free()
	await get_tree().process_frame


func _wait(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _show_card(idx: int) -> void:
	_card = CanvasLayer.new()
	_card.layer = 50
	add_child(_card)
	var bg := ObsBackdrop.new()
	bg.rings_center = Vector2(0.5, 0.5)
	bg.rings = PackedFloat32Array([110.0, 190.0])
	_card.add_child(bg)
	var c := CenterContainer.new()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_card.add_child(c)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 10)
	c.add_child(v)
	var cap := UiKit.caps_label("SOLUTION · UNIT %02d · STAGE %02d" % [GameState.unit_of(idx), idx + 1], 12, UiKit.C_PERI)
	cap.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(cap)
	var t := UiKit.title_label(GameState.SLOT_NAMES[idx], 44)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	for i in CARD_FRAMES:
		await get_tree().physics_frame
	_card.queue_free()


func _show_end() -> void:
	var l := CanvasLayer.new()
	add_child(l)
	l.add_child(ObsBackdrop.new())
	var c := CenterContainer.new()
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	l.add_child(c)
	var t := UiKit.title_label("G R A V I T A   ·   1 – 30", 40)
	c.add_child(t)
	for i in 90:
		await get_tree().physics_frame


func _run(path: String) -> void:
	var stage: Node = load(path).instantiate()
	if not stage.star_solution_thrust.is_empty():
		stage.solution_thrust = stage.star_solution_thrust
		stage.launch_frame = stage.star_launch_frame
	var done := [false]
	stage.stage_cleared.connect(func(_s: bool, _f: float) -> void: done[0] = true)
	stage.stage_failed.connect(func(r: String) -> void:
		push_warning("reel: %s failed %s" % [path, r])
		done[0] = true)
	add_child(stage)
	while not done[0] and stage.frame < MAX_FRAMES:
		await get_tree().physics_frame
	for i in HOLD_FRAMES:
		await get_tree().physics_frame
	stage.queue_free()
	await get_tree().process_frame
