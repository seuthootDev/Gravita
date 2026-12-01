extends Node

## 메뉴 흐름 테스트: 진행도 초기화 → 선택 화면 → Stage1(해법 입력, 저장 켜짐) → 클리어 패널 첫 버튼("다음 스테이지") → Stage2
## → Stage5(마지막, 해법 입력) → 클리어 패널 첫 버튼("엔딩 보기") → Ending → 선택 화면.
## 진행도 유지 확인: 시작할 때 직전 실행이 남긴 디스크 기록을 `[FLOW] persisted ...`로 출력한다(초기화 전). 두 번 실행하면 둘째 줄에 true가 나와야 한다.
## 출력: [FLOW] ... 줄들, 마지막 줄 `[FLOW] DONE ok=<bool>`. 끝나면 선택 화면에 머문다(스크린샷용).
## 실행: project_run(mode="custom", scene="res://scenes/tests/FlowRunner.tscn", autosave=false) 후 logs_read(source="game").
## 주의: user://progress.cfg를 지운다.

var _ok := true
var _injected_at := -1
var _inject_target := "Stage1"


func _ready() -> void:
	# current_scene에서 빼 두면 씬 전환이 이 노드를 지우지 않는다(루트 자식으로 계속 산다).
	get_tree().current_scene = null
	await get_tree().process_frame
	var disk := ConfigFile.new()
	var loaded := disk.load(GameState.SAVE_PATH) == OK
	print("[FLOW] persisted from previous run: file=%s stage1_stars=%d stage5_stars=%d slot2_unlocked=%s" % [
		loaded, disk.get_value("stage1", "stars", 0), disk.get_value("stage5", "stars", 0), GameState.is_slot_unlocked(1)])
	GameState.reset_progress()
	_check("fresh: stage2 locked", not GameState.is_slot_unlocked(1))

	GameState.goto_stage_select()
	await _wait_scene("StageSelect")
	var cell := _first_cell()
	_check("select: cell1 enabled", cell != null and not cell.disabled)
	# 스테이지가 트리에 들어오는 순간(첫 물리 프레임 전) 해법 입력을 꽂는다. replay_mode는 끈 채라 저장이 된다.
	get_tree().node_added.connect(_on_node_added)
	cell.pressed.emit()  # 마우스 클릭과 같은 경로

	var stage := await _wait_scene("Stage1")
	_check("stage1 uses solution input from frame 0", _injected_at == 0)
	var res := [""]
	stage.stage_cleared.connect(func(s: int, _f: float) -> void: res[0] = "WIN stars=%d" % s)
	stage.stage_failed.connect(func(r: String) -> void: res[0] = "FAIL(%s)" % r)
	while res[0] == "" and stage.frame < 3600:
		await get_tree().physics_frame
	print("[FLOW] stage1 %s" % res[0])
	_check("stage1 cleared", res[0].begins_with("WIN"))
	await get_tree().create_timer(0.6).timeout  # HUD.BUTTON_ARM_DELAY(0.4) 이후
	var btn := _first_button(stage.get_node("HUD"))
	print("[FLOW] clear panel button: %s" % (btn.text if btn else "none"))
	_check("clear panel: next stage button", btn != null and btn.text == "다음 스테이지")
	btn.pressed.emit()

	await _wait_scene("Stage2")
	_check("after clear: stage1 stars > 0", GameState.get_stars("stage1") > 0)
	_check("after clear: slot2 unlocked", GameState.is_slot_unlocked(1))

	# 마지막 스테이지 → 엔딩
	_inject_target = "Stage5"
	_injected_at = -1
	get_tree().node_added.connect(_on_node_added)
	GameState.goto_stage("stage5")
	var s5 := await _wait_scene("Stage5")
	_check("stage5 uses solution input from frame 0", _injected_at == 0)
	res[0] = ""
	s5.stage_cleared.connect(func(s: int, _f: float) -> void: res[0] = "WIN stars=%d" % s)
	s5.stage_failed.connect(func(r: String) -> void: res[0] = "FAIL(%s)" % r)
	while res[0] == "" and s5.frame < 3600:
		await get_tree().physics_frame
	print("[FLOW] stage5 %s" % res[0])
	_check("stage5 cleared", res[0].begins_with("WIN"))
	await get_tree().create_timer(0.6).timeout
	btn = _first_button(s5.get_node("HUD"))
	print("[FLOW] stage5 clear panel button: %s" % (btn.text if btn else "none"))
	_check("final clear panel: ending button", btn != null and btn.text == "엔딩 보기")
	btn.pressed.emit()
	_check("ending reached", await _wait_scene("Ending") != null)
	_check("after clear: stage5 stars saved", GameState.get_stars("stage5") > 0)

	GameState.goto_stage_select()
	await _wait_scene("StageSelect")
	print("[FLOW] DONE ok=%s" % _ok)


func _on_node_added(n: Node) -> void:
	if n.get_parent() == get_tree().root and n.name == _inject_target:
		n.input = ThrustInput.replay(n.solution_thrust)
		_injected_at = n.frame
		get_tree().node_added.disconnect(_on_node_added)


func _check(what: String, cond: bool) -> void:
	print("[FLOW] %s %s" % ["PASS" if cond else "FAIL", what])
	_ok = _ok and cond


func _wait_scene(root_name: String) -> Node:
	for i in 600:
		await get_tree().process_frame
		var s := get_tree().current_scene
		if s and s.name == root_name and s.is_node_ready():
			return s
	_check("scene %s loaded" % root_name, false)
	return null


func _first_cell() -> Button:
	return _first_button(get_tree().current_scene)


func _first_button(n: Node) -> Button:
	for b in n.find_children("*", "Button", true, false):
		if (b as Button).visible and (b as Button).custom_minimum_size.y >= 40:
			return b
	return null
