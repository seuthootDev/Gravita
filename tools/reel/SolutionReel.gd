extends Node

## 해답 영상(사람 요청 2026-12-08): 시작 화면 · 스테이지 선택 도입 뒤 모든 스테이지를 저장된 해법으로 차례로 재생한다. 별 해법이 있으면 별 해법, 구조 캡슐 칸(RESCUE_RUNS)은 구조하는 길.
## 녹화: Godot --write-movie <out.avi> --fixed-fps 60 res://tools/reel/SolutionReel.tscn (끝나면 스스로 종료).

const CARD_FRAMES := 75
const HOLD_FRAMES := 70
const MAX_FRAMES := 7200
## 사람 2026-12-12: 구조 캡슐이 있는 칸은 별 해법 대신 구조하는 길(엔진에서 rescued=true + WIN 확인, 2026-12-13 · 83은 본 맵 2 입력, 2026-12-16).
const RESCUE_RUNS := {
	"stage71": {"launch": 30, "thrust": [86, 126]},
	"stage73": {"launch": 300, "thrust": [304, 328]},
	"stage75": {"launch": 210, "thrust": [210, 245]},
	"stage80": {"launch": 80, "thrust": [80, 111]},
	"stage83": {"launch": 60, "thrust": [240, 271]},
}

var _card: CanvasLayer


## 나눠 녹화(디스크 절약): 사용자 인자 `-- <첫 번호> <끝 번호>`(1부터). 도입은 첫 번호가 1일 때만, 끝 화면은 끝 번호가 마지막일 때만.
func _ready() -> void:
	var a := OS.get_cmdline_user_args()
	var first := int(a[0]) if a.size() > 0 else 1
	var last := int(a[1]) if a.size() > 1 else GameState.STAGES.size()
	GameState.replay_mode = true
	if first <= 1:
		await _show_intro()
	for entry in GameState.STAGES:
		var idx := GameState.stage_index(entry.id)
		if idx + 1 < first or idx + 1 > last:
			continue
		await _show_card(idx)
		await _run(entry.path, entry.id)
	if last >= GameState.STAGES.size():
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
	var t := UiKit.title_label("G R A V I T A   ·   1 – %d" % GameState.STAGES.size(), 40)
	c.add_child(t)
	for i in 90:
		await get_tree().physics_frame


func _run(path: String, id := "") -> void:
	var stage: Node = load(path).instantiate()
	if RESCUE_RUNS.has(id):
		stage.solution_thrust = PackedInt32Array(RESCUE_RUNS[id].thrust)
		stage.launch_frame = RESCUE_RUNS[id].launch
	elif not stage.star_solution_thrust.is_empty():
		stage.solution_thrust = stage.star_solution_thrust
		stage.launch_frame = stage.star_launch_frame
	var done := [false]
	stage.stage_cleared.connect(func(_s: bool, _f: float) -> void:
		if RESCUE_RUNS.has(id):
			print("reel: %s rescued=%s" % [id, stage.get("rescued")])
		done[0] = true)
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
