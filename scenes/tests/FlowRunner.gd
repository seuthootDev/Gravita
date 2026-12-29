extends Node

## 메뉴 흐름 테스트: 옛 저장 이전 → 진행도 초기화 → 선택 화면(150칸 29페이지 = 단원마다 한 페이지, 페이지 넘김 T22·T41·T57·T73·T90·T95b·T109·T117b·T125·T131·T135·T140·T146·T150·T155·T160) → Stage1(해법 입력, 저장 켜짐, 씬의 별) → 클리어 패널 첫 버튼("다음 스테이지")
## → Stage2 → 마지막으로 만든 스테이지(STAGES 끝, 해법 입력) → 클리어 패널 첫 버튼(stage150 전에는 "스테이지 선택" → 선택 화면이 새 칸의 페이지) → (stage150이면 흰 번짐 → Credits → 메뉴, TC) → 준비 단계·별 먹고 실패 검사 → 선택 화면.
## 진행도 유지 확인: 시작할 때 직전 실행이 남긴 디스크 기록을 `[FLOW] persisted ...`로 출력한다(초기화 전). 두 번 실행하면 둘째 줄에 true가 나와야 한다.
## 출력: [FLOW] ... 줄들, 마지막 줄 `[FLOW] DONE ok=<bool>`. 끝나면 선택 화면에 머문다(스크린샷용).
## 실행: project_run(mode="custom", scene="res://scenes/tests/FlowRunner.tscn", autosave=false) 후 logs_read(source="game").
## 주의: user://progress.cfg를 지운다.

var _ok := true
var _injected_at := -1
var _inject_target := "Stage1"
## 비어 있지 않으면 _on_node_added가 씬의 해법 대신 이 추진 구간을 꽂는다(T19 아이템 검사).
var _inject_sol := PackedInt32Array()
var _inject_launch := -1  # 0 이상이면 _inject_sol과 함께 쓸 출발 프레임(구조 해법)
## 구조하며 깨는 해법.
const RESCUE_RUNS := preload("res://scenes/tests/RescueRuns.gd").RUNS


func _ready() -> void:
	# current_scene에서 빼 두면 씬 전환이 이 노드를 지우지 않는다(루트 자식으로 계속 산다).
	get_tree().current_scene = null
	GameState.dev_unlock_all = false  # 해금 순서를 검사하므로 개발용 전 칸 해금을 끈다.
	await get_tree().process_frame
	var disk := ConfigFile.new()
	var loaded := disk.load(GameState.SAVE_PATH) == OK
	print("[FLOW] persisted from previous run: file=%s stage1_cleared=%s stage1_star=%s stage5_cleared=%s slot2_unlocked=%s inventory_up=%s inventory_down=%s" % [
		loaded, disk.get_value(GameState.sec("stage1"), "cleared", false), disk.get_value(GameState.sec("stage1"), "star", false),
		disk.get_value(GameState.sec("stage5"), "cleared", false), GameState.is_slot_unlocked(1),
		disk.get_value(GameState.sec("inventory"), "gravity_up", 0), disk.get_value(GameState.sec("inventory"), "gravity_down", 0)])
	_check_migration()
	_check_galaxy_migration()
	GameState.reset_progress()
	_check("fresh: stage2 locked", not GameState.is_slot_unlocked(1))

	GameState.goto_stage_select()
	await _wait_scene("StageSelect")
	await _check_select_pages()
	var cell := _first_cell()
	_check("select: cell1 enabled", cell != null and not cell.disabled)
	# 스테이지가 트리에 들어오는 순간(첫 물리 프레임 전) 해법 입력을 꽂는다. replay_mode는 끈 채라 저장이 된다.
	get_tree().node_added.connect(_on_node_added)
	cell.pressed.emit()  # 마우스 클릭과 같은 경로

	var stage := await _wait_scene("Stage1")
	_check("stage1 uses solution input from frame 0", _injected_at == 0)
	_check("items: no item bar without inventory (T20)", not stage.get_node("HUD")._items_on)
	# 씬에 놓인 별(T12)을 해법 경로에서 먹어야 한다.
	var pickup := stage.get_node("StarPickup") as Area2D
	var res := [""]
	stage.stage_cleared.connect(func(s: bool, _f: float) -> void: res[0] = "WIN star=%s" % s)
	stage.stage_failed.connect(func(r: String) -> void: res[0] = "FAIL(%s)" % r)
	while res[0] == "" and stage.frame < 7200:
		await get_tree().physics_frame
	print("[FLOW] stage1 %s" % res[0])
	_check("stage1 cleared with star", res[0] == "WIN star=true")
	_check("star pickup hidden after collect", not pickup.get_node("Sprite2D").visible)
	await get_tree().create_timer(0.6).timeout  # HUD.BUTTON_ARM_DELAY(0.4) 이후
	var btn := _first_button(stage.get_node("HUD"))
	print("[FLOW] clear panel button: %s" % (btn.text if btn else "none"))
	_check("clear panel: next stage button", btn != null and btn.text == tr("UI_NEXT_STAGE"))
	btn.pressed.emit()

	await _wait_scene("Stage2")
	_check("after clear: stage1 cleared + star saved", GameState.is_cleared("stage1") and GameState.has_star("stage1") and GameState.total_stars() == 1)
	_check("after clear: slot2 unlocked", GameState.is_slot_unlocked(1))

	await _check_mid_unit_clear("stage65")  # T117: 단원 마무리(마지막 칸 아님) 클리어 → 보상 → 다음 단원 첫 칸
	await _check_mid_unit_clear("stage75")  # T121: 단원 14 마무리 → 보상 → 단원 15 첫 칸(76)
	await _check_mid_unit_clear("stage80")  # T129: 단원 15 마무리 → 보상 → 단원 16 첫 칸(81)
	await _check_mid_unit_clear("stage85")  # T129: 단원 16 마무리(테서랙트 + 피날레) → 보상 → 단원 17 첫 칸(86)
	await _check_mid_unit_clear("stage90")  # T133: 단원 17 마무리(테서랙트 + 피날레) → 보상 → 단원 18 첫 칸(91)
	await _check_mid_unit_clear("stage95")  # T133: 단원 18 마무리(피날레) → 보상 → 단원 19 첫 칸(96)
	await _check_mid_unit_clear("stage100")  # T137a: 단원 19 마무리(피날레) → 보상 → 단원 20 첫 칸(101)
	await _check_mid_unit_clear("stage105")  # T137j: 단원 20 마무리(피날레) → 보상 → 단원 21 첫 칸(106)
	await _check_mid_unit_clear("stage110")  # T142a: 단원 21 마무리(피날레) → 보상 → 단원 22 첫 칸(111)
	await _check_mid_unit_clear("stage115")  # T146(BACKLOG T143): 단원 22 마무리(피날레) → 보상 → 단원 23 첫 칸(116)
	await _check_mid_unit_clear("stage120")  # T147a: 단원 23 마무리(피날레) → 보상 → 단원 24 첫 칸(121)
	await _check_mid_unit_clear("stage125")  # T147f: 단원 24 마무리(피날레) → 보상 → 단원 25 첫 칸(126)
	await _check_mid_unit_clear("stage130")  # T152a: 단원 25 마무리(피날레) → 보상 → 단원 26 첫 칸(131)
	await _check_mid_unit_clear("stage140")  # T156a: 단원 27 마무리(피날레) → 보상 → 단원 28 첫 칸(141)
	if GameState.stage_index("stage146") >= 0:  # T156e: 단원 28 마무리(피날레) → 보상 → 단원 29 첫 칸(146). 146이 생기면 켜짐(T158a)
		await _check_mid_unit_clear("stage145")
	# 마지막으로 만든 스테이지(STAGES 끝) → 엔딩. 10칸이 다 차기 전에는 "스테이지 선택" 버튼이다.
	var last_id: String = GameState.STAGES[-1].id
	var last_name: String = String(GameState.STAGES[-1].path).get_file().get_basename()
	_inject_target = last_name
	_injected_at = -1
	get_tree().node_added.connect(_on_node_added)
	_check("items: inventory empty before %s clear" % last_id, GameState.item_count("gravity_up") == 0 and GameState.item_count("gravity_down") == 0
		and not GameState.arm_item(last_id, "Planet", "gravity_up"))
	GameState.goto_stage(last_id)
	var sl := await _wait_scene(last_name)
	_check("%s uses solution input from frame 0" % last_id, _injected_at == 0)
	res[0] = ""
	sl.stage_cleared.connect(func(s: bool, _f: float) -> void: res[0] = "WIN star=%s" % s)
	sl.stage_failed.connect(func(r: String) -> void: res[0] = "FAIL(%s)" % r)
	while res[0] == "" and sl.frame < 7200:
		await get_tree().physics_frame
	print("[FLOW] %s %s" % [last_id, res[0]])
	_check("%s cleared with star" % last_id, res[0] == "WIN star=true")
	if GameState.is_final_stage(last_id):
		# TC: 마지막 칸은 패널 없이 흰 번짐 → 엔딩 크레딧 → (빨리 감아) 메뉴.
		var cr := await _wait_scene("Credits")
		_check("%s clear -> credits (no panel)" % last_id, cr != null)
		if cr:
			cr.speed_mult = 40
			_check("credits -> menu", await _wait_scene("StartScreen") != null)
			_check("credits seen saved", bool(GameState.get_pref("credits_seen", false)))
			# TCc: 메뉴 "크레딧/라이선스" → 화면 → 메뉴.
			GameState.goto_licenses()
			var lic := await _wait_scene("Licenses")
			_check("menu -> licenses (sections >= 5)", lic != null and lic.section_count() >= 5)
			GameState.goto_menu()
			_check("licenses -> menu", await _wait_scene("StartScreen") != null)
	else:
		await get_tree().create_timer(0.6).timeout
		btn = _first_button(sl.get_node("HUD"))
		print("[FLOW] %s clear panel button: %s" % [last_id, btn.text if btn else "none"])
		_check("%s clear panel button: 스테이지 선택" % last_id, btn != null and btn.text == tr("UI_STAGE_SELECT"))
	_check("after clear: %s cleared + star saved" % last_id, GameState.is_cleared(last_id) and GameState.has_star(last_id))
	if GameState.UNIT_REWARDS.has(last_id):
		# T56: 무작위 보상을 없앴다 — 표 그대로 받는다.
		var want_reward: Dictionary = GameState.UNIT_REWARDS[last_id]
		_check("%s clear: unit reward notice (last_reward)" % last_id, GameState.last_reward == want_reward and not want_reward.is_empty())
		var got := true
		for item in want_reward:
			got = got and GameState.item_count(item) == want_reward[item]
		_check("%s clear: reward added to inventory" % last_id, got)
		# T47: 아래 아이템 검사(_check_items)는 빈 인벤토리에서 시작한다 → 마지막 칸 보상을 지운다(받은 적 없는 상태로).
		if GameState._cfg.has_section(GameState.sec(GameState.INVENTORY_SECTION)):
			GameState._cfg.erase_section(GameState.sec(GameState.INVENTORY_SECTION))
		GameState._cfg.save(GameState.SAVE_PATH)
	if last_id == "stage15":
		_check("stage15 first clear reward off=2 invert=1 (T29)", GameState.item_count("gravity_off") == 2
			and GameState.item_count("gravity_invert") == 1 and GameState.shown_items() == ["gravity_off", "gravity_invert"])
	_check("final stage is stage150", GameState.is_final_stage("stage150") and not GameState.is_final_stage("stage149"))
	# T22·T95b: 마지막 칸 전이면 "스테이지 선택" → 선택 화면은 새로 열린 칸의 단원 페이지(Stage 10 클리어 → 2페이지 = 단원 2)로 연다.
	if not GameState.is_final_stage(last_id):
		btn.pressed.emit()
		var sel := await _wait_scene("StageSelect")
		# 사람 2026-12-13(GameState.goto_stage_select): 다음 칸이 만들어져 있을 때만 다음 칸의 단원, 아니면("준비 중") 깬 칸의 단원.
		var want_slot := GameState.slot_of(last_id)
		if GameState.stage_index(GameState.slot_id(want_slot + 1)) >= 0:
			want_slot += 1
		var want_page := GameState.unit_of(want_slot) - 1
		print("[FLOW] select after %s clear: page=%d" % [last_id, sel.page])
		_check("select after %s clear opens page %d (slot %d)" % [last_id, want_page + 1, want_slot + 1], sel.page == want_page
			and sel._cells[want_slot].visible)
	_check_unit_rewards()

	await _check_prep_phase()
	await _check_delayed_launch()
	await _check_items()
	await _check_rescue()
	await _check_big_map()
	await _check_goal_cover()
	await _check_stats()

	GameState.goto_stage_select()
	await _wait_scene("StageSelect")
	print("[FLOW] DONE ok=%s" % _ok)


## T56 보상 표: 10 연료 1.5배 2, 20 보호막 2, 30 기존 5종 각 1, 15·25 없음(사람 2026-12-08). 무작위 없음.
func _check_unit_rewards() -> void:
	_check("rewards: stage10 fuel_boost 2", GameState.unit_reward("stage10") == {"fuel_boost": 2})
	_check("rewards: stage20 shield 2", GameState.unit_reward("stage20") == {"shield": 2})
	_check("rewards: stage30 = 5 old kinds x1", GameState.unit_reward("stage30") == {"gravity_up": 1, "gravity_down": 1,
		"gravity_off": 1, "gravity_invert": 1, "ability_off": 1})
	# INBOX 2026-12-22 18:15 보상표(docs/tasks/INBOX-unit-rewards.md): 다음 다섯 칸 지름길 + 곁들임 1~2 + 가끔 연료·보호막.
	var want := {
		"stage35": {"gravity_up": 1, "gravity_invert": 1, "gravity_down": 1},
		"stage40": {"ability_off": 1, "gravity_off": 1, "gravity_down": 1, "gravity_up": 1, "fuel_boost": 1},
		"stage45": {"ability_off": 2, "gravity_up": 1, "gravity_invert": 1, "gravity_down": 1},
		"stage50": {"gravity_down": 1, "gravity_off": 1, "ability_off": 1},
		"stage55": {"gravity_off": 1, "gravity_down": 2, "gravity_up": 1, "shield": 1},
		"stage60": {"ability_off": 2, "gravity_down": 1, "gravity_invert": 1},
		"stage65": {"ability_off": 1, "gravity_down": 2, "gravity_off": 1, "gravity_up": 1},
		"stage70": {"ability_off": 1, "gravity_down": 1, "gravity_off": 1, "gravity_invert": 1, "fuel_boost": 1},
		"stage75": {"ability_off": 3, "gravity_down": 1, "gravity_up": 1},
		"stage80": {"gravity_up": 1, "gravity_down": 1, "ability_off": 1, "gravity_off": 1},
		"stage85": {"ability_off": 2, "gravity_down": 1, "gravity_invert": 1, "shield": 1},
		"stage90": {"gravity_off": 1, "gravity_down": 1, "ability_off": 1, "gravity_up": 1},
		"stage95": {"ability_off": 1, "gravity_down": 1, "gravity_off": 1},
		"stage100": {"ability_off": 3, "gravity_off": 1, "gravity_invert": 1, "fuel_boost": 1},
		"stage105": {"ability_off": 2, "gravity_down": 1, "gravity_up": 1, "shield": 1},
		"stage110": {"ability_off": 3, "gravity_off": 1, "gravity_down": 1},
		"stage115": {"ability_off": 4, "gravity_invert": 1, "gravity_off": 1, "fuel_boost": 1},
		"stage120": {"ability_off": 4, "gravity_down": 1, "gravity_up": 1},
		"stage125": {"ability_off": 3, "gravity_down": 1, "gravity_off": 1, "shield": 1},
		"stage130": {"ability_off": 3, "gravity_down": 1, "gravity_invert": 1},
		"stage135": {"ability_off": 3, "gravity_down": 1, "gravity_up": 1, "gravity_off": 1, "fuel_boost": 1},
		"stage140": {"ability_off": 4, "gravity_down": 1, "gravity_invert": 1, "shield": 1},
		"stage145": {"ability_off": 2, "gravity_down": 2, "gravity_up": 1},
	}
	var same := true
	for id in want:
		same = same and GameState.unit_reward(id) == want[id]
	_check("rewards: stage35~145 = INBOX 18:15 table (%d rows)" % want.size(), same and want.size() == 23)
	_check("rewards: stage15/25/21 none", GameState.unit_reward("stage15").is_empty() and GameState.unit_reward("stage25").is_empty()
		and GameState.unit_reward("stage21").is_empty())


## T117: 마지막 칸이 아닌 단원 마무리(예: 65)를 해법으로 클리어 → 보상 표 그대로 받음 → "다음 스테이지" → 다음 단원 첫 칸.
## 끝나면 받은 보상을 지워 뒤 검사(빈 인벤토리에서 시작)를 그대로 둔다.
func _check_mid_unit_clear(id: String) -> void:
	var path: String = GameState.STAGES[GameState.slot_of(id)].path
	_inject_target = path.get_file().get_basename()
	_injected_at = -1
	get_tree().node_added.connect(_on_node_added)
	GameState.goto_stage(id)
	var st := await _wait_scene(_inject_target)
	var res := [""]
	st.stage_cleared.connect(func(s: bool, _f: float) -> void: res[0] = "WIN star=%s" % s)
	st.stage_failed.connect(func(r: String) -> void: res[0] = "FAIL(%s)" % r)
	while res[0] == "" and st.frame < 7200:
		await get_tree().physics_frame
	print("[FLOW] %s %s" % [id, res[0]])
	_check("%s cleared with star (solution from frame 0)" % id, res[0] == "WIN star=true" and _injected_at == 0)
	await get_tree().create_timer(0.6).timeout
	var want_reward: Dictionary = GameState.UNIT_REWARDS[id]
	var got := GameState.last_reward == want_reward
	for item in want_reward:
		got = got and GameState.item_count(item) == want_reward[item]
	_check("%s clear: unit reward %s in notice + inventory" % [id, want_reward], got)
	# 다음 칸이 있으면 "다음 스테이지"(HUD) → 다음 단원 첫 칸으로 바로 간다.
	var btn := _first_button(st.get_node("HUD"))
	_check("%s clear panel button: 다음 스테이지" % id, btn != null and btn.text == tr("UI_NEXT_STAGE"))
	var next_id: String = GameState.STAGES[GameState.slot_of(id) + 1].id
	var next_name: String = String(GameState.STAGES[GameState.slot_of(id) + 1].path).get_file().get_basename()
	btn.pressed.emit()
	var nx := await _wait_scene(next_name)
	print("[FLOW] after %s clear -> %s (unit %d)" % [id, next_id, GameState.unit_of(GameState.slot_of(next_id))])
	_check("%s clear -> next stage %s (unit %d first slot) opens, slot unlocked" % [id, next_id, GameState.unit_of(GameState.slot_of(next_id))],
		nx != null and GameState.is_slot_unlocked(GameState.slot_of(next_id))
		and GameState.unit_of(GameState.slot_of(next_id)) == GameState.unit_of(GameState.slot_of(id)) + 1)
	GameState.goto_stage_select()
	await _wait_scene("StageSelect")
	if GameState._cfg.has_section(GameState.sec(GameState.INVENTORY_SECTION)):
		GameState._cfg.erase_section(GameState.sec(GameState.INVENTORY_SECTION))
	GameState._cfg.save(GameState.SAVE_PATH)


## T95b: 선택 화면 한 페이지 = 한 단원(UNITS). 150칸 = 29페이지, 단원 1 = 10칸(5×2), 그 뒤 5칸. E/Q·가장자리 ←/→·단원 목록 클릭으로 넘긴다.
func _check_select_pages() -> void:
	var sel := get_tree().current_scene
	var cells := sel.find_children("*", "Button", true, false).filter(
		func(b: Button) -> bool: return b.custom_minimum_size.y >= 100)
	var shown := cells.filter(func(b: Button) -> bool: return b.visible)
	_check("select: %d slot cells, %d on page 1 (2 rows), %d pages" % [cells.size(), shown.size(), sel.page_count()],
		cells.size() == GameState.SLOT_COUNT and GameState.SLOT_COUNT == 150 and sel.page_count() == GameState.UNITS.size()
		and sel.page_count() == 29 and shown.size() == 10 and sel.page == 0 and shown[0] == cells[0]
		and cells[5].global_position.y > cells[0].global_position.y)
	# 사람 2026-12-28: 안 열린 단원은 숫자·화살표·총 칸 수가 안 보이고 넘어갈 수도 없다.
	_key(KEY_E, true)
	_key(KEY_E, false)
	await _frames(2)
	_check("select: fresh save shows unit 1 only (no next arrow, E stays, no total)", GameState.open_unit_count() == 1 and sel.page == 0
		and sel._unit_btns.filter(func(b: Button) -> bool: return b.visible).size() == 1 and sel._next_btn.disabled
		and not GameState.star_text().contains("150"))
	GameState.dev_unlock_all = true  # 아래는 넘김 검사: 단원만 모두 보이게 한다(칸 잠금은 이미 만들어진 그대로)
	sel.set_page(0)
	_key(KEY_E, true)
	_key(KEY_E, false)
	await _frames(2)
	var shown2 := cells.filter(func(b: Button) -> bool: return b.visible)
	var p2: bool = sel.page == 1 and shown2.size() == 5 and cells[10].visible and cells[14].visible and not cells[15].visible 		and sel._unit_label.text.contains(tr("UI_UNIT") % 2) and not sel._unit_label.text.contains(tr("UI_UNIT") % 3)
	_key(KEY_Q, true)
	_key(KEY_Q, false)
	await _frames(2)
	_check("select: E -> page 2 (unit 2 only, 5 cells), Q -> page 1", p2 and sel.page == 0 and sel._unit_label.text.contains(tr("UI_UNIT") % 1))
	# 단원마다 한 페이지: E를 누를 때마다 다음 단원, 마지막(단원 29 · 146–150)에서 E는 그대로.
	var each := true
	for p in range(1, 29):
		_key(KEY_E, true)
		_key(KEY_E, false)
		await _frames(2)
		var u: Dictionary = GameState.UNITS[p]
		var vis := cells.filter(func(b: Button) -> bool: return b.visible)
		each = each and sel.page == p and vis.size() == int(u.last) - int(u.first) + 1 and vis[0] == cells[int(u.first) - 1] 			and sel._unit_label.text.begins_with(tr("UI_UNIT") % u.unit + " ")
	_key(KEY_E, true)
	_key(KEY_E, false)
	await _frames(2)
	print("[FLOW] select last page title: %s" % sel._unit_label.text)
	_check("select: E x28 -> one unit per page up to unit 29 · 146-150 (stays, 5 cells), cells 133~150 not playable", each and sel.page == 28
		and sel._unit_label.text.contains("146–150") and cells[145].visible and cells[149].visible and not cells[144].visible
		and cells.slice(132, 150).all(func(b: Button) -> bool: return b.disabled))
	# T131·T135·T140·T146·T150·T155·T160: 91~ 단원 이름은 번역 키 → 화면에는 tr() 값(키 글자가 그대로 보이면 안 됨).
	_check("select: unit 29 title is translated (no raw key)", not sel._unit_title.text.contains("UNIT29_NAME")
		and sel._unit_title.text.contains(tr("UNIT29_NAME")) and tr("UNIT29_NAME") != "UNIT29_NAME")
	# 가장자리: 단원 1 윗줄 끝(5) → = 단원 2 첫 칸(11), ← = 다시 5. 단원 2 끝(15) → = 단원 3 첫 칸(16), ← = 15.
	sel.set_page(0)
	cells[4].grab_focus()
	_key(KEY_RIGHT, true)
	_key(KEY_RIGHT, false)
	await _frames(2)
	var r: bool = sel.page == 1 and get_viewport().gui_get_focus_owner() == cells[10]
	_key(KEY_LEFT, true)
	_key(KEY_LEFT, false)
	await _frames(2)
	var l: bool = sel.page == 0 and get_viewport().gui_get_focus_owner() == cells[4]
	sel.set_page(1)
	cells[14].grab_focus()
	_key(KEY_RIGHT, true)
	_key(KEY_RIGHT, false)
	await _frames(2)
	var r2: bool = sel.page == 2 and get_viewport().gui_get_focus_owner() == cells[15]
	_key(KEY_LEFT, true)
	_key(KEY_LEFT, false)
	await _frames(2)
	_check("select: edge right/left 5<->11, 15<->16", r and l and r2 and sel.page == 1 and get_viewport().gui_get_focus_owner() == cells[14])
	# 단원 목록: 단원 4 줄을 누르면 4번째 페이지(칸 21~25), 강조는 그 줄 하나.
	sel._unit_btns[3].pressed.emit()
	await _frames(2)
	_check("select: unit list click -> unit 4 page", sel.page == 3 and cells[20].visible and not cells[25].visible
		and sel._unit_label.text.contains("21–25"))
	GameState.dev_unlock_all = false
	sel.set_page(0)
	cells[0].grab_focus()


func _frames(n: int) -> void:
	for k in n:
		await get_tree().process_frame


## T13d: Stage3 소행성은 출발 전에도 움직이고 STAGE3_PERIOD_FRAMES마다 되풀이한다.
## replay_mode로 해법을 0 / 한 주기 / 위험 위상(STAGE3_BAD_LAUNCH)만큼 밀어 돌린다:
## 한 주기 뒤 같은 위상에서 출발하면 바로 출발과 결과가 같고, 위험 위상에서 출발하면 소행성에 맞는다.
const STAGE3_PERIOD_FRAMES := 1848
const STAGE3_BAD_LAUNCH := 348  # T15c: 관대한 판정 뒤 위험 창 324~372의 가운데(옛 390)


func _check_delayed_launch() -> void:
	var runs := []
	for delay in [0, STAGE3_PERIOD_FRAMES, STAGE3_BAD_LAUNCH]:
		_delay = delay
		GameState.replay_mode = true
		get_tree().node_added.connect(_on_node_added_delay)
		GameState.goto_stage("stage3")
		var st := await _wait_scene("Stage3")
		var r := {"res": "", "fuel": 0.0}
		st.stage_cleared.connect(func(sc: bool, f: float) -> void:
			r["res"] = "WIN star=%s" % sc
			r["fuel"] = f)
		st.stage_failed.connect(func(why: String) -> void: r["res"] = "FAIL(%s)" % why)
		# T48(BACKLOG [T22]·[T42]): _wait_scene이 돌아올 때 이미 frame delay+1을 지났을 수 있다(fps 의존) →
		# 출발 뒤 프레임 오프셋(frame − delay)마다 소행성 위치를 모아, 두 실행에 공통인 가장 이른 오프셋에서 비교한다.
		var ast := {}
		while r["res"] == "" and st.frame < 7200 + delay:
			await get_tree().physics_frame
			var off: int = st.frame - delay
			if off >= 1 and off <= 60:
				ast[off] = (st.get_node("Asteroid") as Node2D).global_position
		r.frames = st.frame - delay
		r.ast = ast
		runs.append(r)
		var first: int = ast.keys().min() if not ast.is_empty() else -1
		print("[FLOW] stage3 delay=%d %s frames=%d fuel_left=%.3f asteroid_at_launch+%d=%s" % [delay, r.res, r.frames, r.fuel, first, ast.get(first, Vector2.ZERO)])
	GameState.replay_mode = false
	var same_ast := false
	for off in range(1, 61):
		if runs[0].ast.has(off) and runs[1].ast.has(off):
			same_ast = (runs[0].ast[off] as Vector2).is_equal_approx(runs[1].ast[off])
			break
	_check("stage3: launch one period later == launch at once (same asteroid phase)", runs[0].res == "WIN star=true"
		and runs[1].res == runs[0].res and runs[1].frames == runs[0].frames and is_equal_approx(runs[1].fuel, runs[0].fuel)
		and same_ast)
	_check("stage3: launch at bad phase hits asteroid", runs[2].res == "FAIL(HAZARD)")


var _delay := 0


func _on_node_added_delay(n: Node) -> void:
	if n.get_parent() == get_tree().root and n.name == "Stage3":
		var sol := PackedInt32Array()
		for v in n.solution_thrust:
			sol.append(v + _delay)
		n.solution_thrust = sol
		n.launch_frame += _delay
		get_tree().node_added.disconnect(_on_node_added_delay)


func _on_node_added(n: Node) -> void:
	if n.get_parent() == get_tree().root and n.name == _inject_target:
		var sol: PackedInt32Array = n.solution_thrust
		# Stage 11~(T22): 별 해법이 따로 있으면 그것으로 별까지 확인한다.
		if not n.star_solution_thrust.is_empty():
			sol = n.star_solution_thrust
			n.launch_frame = n.star_launch_frame
		if not _inject_sol.is_empty():
			sol = _inject_sol
			if _inject_launch >= 0:
				n.launch_frame = _inject_launch
		var tess: Dictionary = n.tess_solution
		if tess.is_empty():
			n.input = ThrustInput.replay(sol, n.launch_frame)
		else:
			# T129: 테서랙트 스테이지는 리플레이 모드처럼 층마다 입력을 갈아 끼운다 — 본 맵 1·방 = tess_solution,
			# 본 맵 2(frame 0부터) = 위 해법(StageBase가 replay_mode에서만 하던 일, 키보드 모드라 여기서 한다).
			n.input = ThrustInput.replay(PackedInt32Array(tess.get("thrust", [])), int(tess.get("launch_frame", 0)))
			var lf: int = n.launch_frame
			var tess_b: Dictionary = n.tess_solution_b
			n.tess_phase_changed.connect(func(phase: int) -> void:
				if phase == 2:  # StageBase.Tess.MAIN2
					n.input = ThrustInput.replay(sol, lf)
				elif phase == 0 and int(n.tess_layer) == 2:  # T157 이중 MAIN2 = tess_solution_b
					n.input = ThrustInput.replay(PackedInt32Array(tess_b.get("thrust", [])), int(tess_b.get("launch_frame", 0))))
		_injected_at = n.frame
		get_tree().node_added.disconnect(_on_node_added)


## T38 플레이 기록: Stage 4(키보드 모드)에서 출발 → 실패 → R → 출발·클리어 → R → 출발·클리어, 리플레이 모드는 세지 않는다.
func _check_stats() -> void:
	var id := "stage4"
	_check("stats: stage1 first clear in 1 launch", GameState.get_stat("stage1", "first_clear_attempts") == 1.0
		and GameState.get_stat("stage1", "first_clear_seconds") > 0.0)
	_check("stats: stage4 empty before", GameState.get_stat(id, "attempts") == 0.0 and GameState.get_stat(id, "play_seconds") == 0.0)
	GameState.goto_stage(id)
	var st := await _wait_scene("Stage4")
	for i in 30:
		await get_tree().physics_frame
	st.launch()
	_check("stats: launch -> attempts 1", GameState.get_stat(id, "attempts") == 1.0)
	st.game_over("HAZARD")
	_check("stats: fail -> attempts 1, no clear record", GameState.get_stat(id, "attempts") == 1.0
		and GameState.get_stat(id, "first_clear_attempts") == 0.0 and not GameState.is_cleared(id))
	for i in 30:
		await get_tree().physics_frame
	GameState.restart_stage()
	await _wait_reload(st.get_instance_id())
	st = await _wait_scene("Stage4")
	var t1 := GameState.get_stat(id, "play_seconds")
	print("[FLOW] stats: play_seconds after R = %.2f" % t1)
	_check("stats: R adds stay time (>= 0.9 s), attempts unchanged", t1 >= 0.9 and GameState.get_stat(id, "attempts") == 1.0)
	for i in 20:
		await get_tree().physics_frame
	st.launch()
	st.win()
	var fcs := GameState.get_stat(id, "first_clear_seconds")
	_check("stats: first clear -> first_clear_attempts 2, seconds = play_seconds > R time",
		GameState.get_stat(id, "first_clear_attempts") == 2.0 and is_equal_approx(fcs, GameState.get_stat(id, "play_seconds")) and fcs > t1)
	var disk := ConfigFile.new()
	disk.load(GameState.SAVE_PATH)
	_check("stats: saved to disk", int(disk.get_value(GameState.sec(id), "attempts", 0)) == 2 and int(disk.get_value(GameState.sec(id), "first_clear_attempts", 0)) == 2)
	GameState.restart_stage()
	await _wait_reload(st.get_instance_id())
	st = await _wait_scene("Stage4")
	st.launch()
	st.win()
	_check("stats: second clear keeps first_clear_* (attempts 3)", GameState.get_stat(id, "attempts") == 3.0
		and GameState.get_stat(id, "first_clear_attempts") == 2.0 and GameState.get_stat(id, "first_clear_seconds") == fcs)
	# 리플레이 모드: 출발·머문 시간 모두 세지 않는다(떠날 때까지 replay_mode를 켜 둔다).
	GameState.replay_mode = true
	GameState.restart_stage()
	await _wait_reload(st.get_instance_id())
	st = await _wait_scene("Stage4")
	var t2 := GameState.get_stat(id, "play_seconds")
	for i in 20:
		await get_tree().physics_frame
	st.launch()
	GameState.goto_stage_select()
	await _wait_scene("StageSelect")
	GameState.replay_mode = false
	_check("stats: replay mode not counted", GameState.get_stat(id, "attempts") == 3.0 and GameState.get_stat(id, "play_seconds") == t2)
	# 해답 링크: 깬 칸은 선택 화면에서 바로, 실패 쪽지는 다섯 번 출발한 뒤부터.
	_check("solution link: 3 launches -> select only", GameState.solution_ready(id, true) and not GameState.solution_ready(id) and not GameState.solution_ready("stage149", true))
	GameState.record_launch(id)
	GameState.record_launch(id)
	_check("solution link: 5 launches -> fail note too", GameState.solution_ready(id) and GameState.solution_url(id).ends_with("/%s/stage-004.md" % GameState.locale()))
	GameState._cfg.set_value(GameState.sec(id), "attempts", 3)
	print("[FLOW] stats checked (stage4): attempts=%d play_seconds=%.2f first_clear=%d/%.2f" % [
		GameState.get_stat(id, "attempts"), GameState.get_stat(id, "play_seconds"),
		GameState.get_stat(id, "first_clear_attempts"), fcs])


## 2차 공통 주의점 1·2: 준비 단계(키보드 모드, Stage3)의 충돌·Space·R·Enter 연타.
func _check_prep_phase() -> void:
	GameState.goto_stage("stage3")
	var st := await _wait_scene("Stage3")
	await get_tree().physics_frame
	_check("small map: no StageCamera, ship camera current (T48)", st.get_node_or_null("StageCamera") == null
		and not st.is_big_map() and (st.ship.get_node("Camera2D") as Camera2D).is_current())
	var ship: Node2D = st.ship
	var start: Vector2 = ship.global_position
	var mover: Node2D = st.get_node("Asteroid")
	var mover_at_f := {}
	# Space를 누르고 있어도 출발·연료 소모가 없어야 한다.
	_key(KEY_SPACE, true)
	_mouse_left(true)
	for i in 40:
		await get_tree().physics_frame
		mover_at_f[st.frame] = mover.global_position
	_key(KEY_SPACE, false)
	await get_tree().physics_frame
	_check("input: left mouse alone = thrust request, ignored before launch", st.input.is_thrusting(st.frame) and not st.launched)
	_mouse_left(false)
	await get_tree().physics_frame
	_check("input: mouse released = no thrust request", not st.input.is_thrusting(st.frame))
	_check("prep: world runs (frame advances), asteroid moves before launch (T13d)", st.frame >= 40
		and mover.global_position.x > mover_at_f.values()[0].x + 20.0)
	_check("hud: no speed before launch", st.get_node("HUD")._speed_num.text == "")
	_check("prep: ship stays, fuel full, not launched", ship.global_position == start and st.fuel_ratio() == 1.0 and not st.launched)
	# 행성 몸체와 소행성에 겹쳐 두어도 실패하지 않는다.
	ship.global_position = st.get_node("PlanetA").global_position
	for i in 20:
		await get_tree().physics_frame
	for i in 20:
		ship.global_position = mover.global_position
		await get_tree().physics_frame
	_check("prep: overlap with planet/asteroid does not fail", not st.finished)
	# R: frame 0 준비 단계로, 세계 위치까지 같게.
	ship.global_position = start
	# 마우스만으로 플레이: 아래 안내 줄의 "R 재시작"·"Esc 메뉴" 글자를 누른다(사람 2026-12-28).
	var hint_btns: Array[Node] = st.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return b.text == "R " + tr("UI_RESTART_BIG") or b.text == "Esc " + tr("UI_MENU"))
	_check("hint: restart and menu are clickable, no focus", hint_btns.size() == 2
		and hint_btns.all(func(b: Button) -> bool: return b.focus_mode == Control.FOCUS_NONE))
	var at: Vector2 = (hint_btns[0] as Button).get_global_rect().get_center()
	_mouse_left(true, at)
	await get_tree().physics_frame
	_mouse_left(false, at)
	await _wait_reload(st.get_instance_id())
	var st2 := await _wait_scene("Stage3")
	print("[FLOW] restart: frame after reload = %d, fps = %d" % [st2.frame, Engine.get_frames_per_second()])
	# 새 씬이 current_scene이 된 뒤 이 줄까지 process 프레임 사이에 물리 프레임이 몇 개 돈다(fps 의존, T22·T40에서 2~3).
	# 옛 씬은 여기서 frame 40 이상이므로 "< 10"이면 frame 0부터 다시 시작한 것이다(T41).
	_check("restart: back to prep at frame 0 (<10 after reload)", st2 != st and not st2.launched and st2.frame < 10)
	var m2: Node2D = st2.get_node("Asteroid")
	var same := true
	for i in 30:
		await get_tree().physics_frame
		if mover_at_f.has(st2.frame) and not m2.global_position.is_equal_approx(mover_at_f[st2.frame]):
			same = false
	_check("restart: world positions match same frame of first try", same)
	# 별 먹고 실패(공통 주의점 4): 씬의 별을 출발 위치로 옮긴다. 출발 전에는 먹히지 않고, 출발하면 먹힌다.
	var pickup := st2.get_node("StarPickup") as Area2D
	pickup.global_position = st2.ship.global_position
	for i in 3:
		await get_tree().physics_frame
	_check("star: not collected before launch", not st2.star_collected and pickup.get_node("Sprite2D").visible)
	# Enter 연타: 한 번만 출발, 두 번째는 무시.
	var launches := [0]
	st2.stage_launched.connect(func() -> void: launches[0] += 1)
	_key(KEY_ENTER, true)
	_key(KEY_ENTER, false)
	_key(KEY_ENTER, true)
	_key(KEY_ENTER, false)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_check("enter key launches", st2.launched)
	st2.launch()
	_check("enter: launched once", st2.launched and launches[0] == 1 and st2.ship.velocity.length() > 0.0)
	# 출발 순간 행성 몸체에 겹쳐 있으면 바로 실패한다(겹침 재통지).
	var res := [""]
	st2.stage_failed.connect(func(r: String) -> void: res[0] = r)
	st2.ship.global_position = st2.get_node("PlanetA").global_position
	for i in 10:
		await get_tree().physics_frame
	_check("after launch: planet overlap fails", res[0] == "PLANET_COLLISION")
	_check("star: collected on launch, not saved after fail", st2.star_collected and not pickup.get_node("Sprite2D").visible
		and not GameState.has_star("stage3") and not GameState.is_cleared("stage3"))
	# 결과 패널 위 Enter: 다시 출발하거나 결과가 바뀌지 않는다.
	st2.launch()
	_key(KEY_ENTER, true)
	_key(KEY_ENTER, false)
	await get_tree().physics_frame
	_check("result panel: enter does not relaunch", launches[0] == 1 and res[0] == "PLANET_COLLISION")
	GameState.restart_stage()
	var st2_id := st2.get_instance_id()
	await _wait_reload(st2_id)
	var st3 := await _wait_scene("Stage3")
	_check("star: R right after fail resets star_collected", st3.get_instance_id() != st2_id and not st3.star_collected)
	print("[FLOW] prep phase checked (stage3)")


## T19 아이템, 2차 공통 주의점 5: Stage 10 첫 클리어 보상 → 걸기 규칙 → 걸고 실패 → R 뒤에도 유지·개수 그대로 → 클리어 때 소모.
## 입력(Stage 10, 행성 중력 약화): [0,30] = MAP_OUT, [0,50] = WIN(ReplayRunner ITEM_TESTS와 같은 효과).
func _check_items() -> void:
	# T24: STAGES 끝이 stage11+가 되면 위 흐름은 stage10을 깨지 않는다 → 여기서 첫 클리어를 준다.
	if not GameState.is_cleared("stage10"):
		GameState.record_clear("stage10", false, 0.0)
	# T36: 같은 이유로 stage15 보상(제거·역중력)도 여기서 준다(없으면 아래 unit2 검사가 조용히 빠진다).
	if not GameState.is_cleared("stage15"):
		GameState.record_clear("stage15", false, 0.0)
	# T43: STAGES 끝이 stage21+가 되면 stage20(능력 무효 3)도 흐름에서 안 깨진다 → 여기서 준다(unit3 검사용).
	if not GameState.is_cleared("stage20"):
		GameState.record_clear("stage20", false, 0.0)
	# T56: 10 = 연료 1.5배 2, 15 = 없음, 20 = 보호막 2. 아래 천체 아이템 검사용 기존 5종은 직접 넣는다(예전 10·15·20 보상 개수).
	_check("items: stage10 first clear fuel_boost=2, stage15 none, stage20 shield=2", GameState.item_count("fuel_boost") == 2
		and GameState.item_count("shield") == 2 and GameState.item_count("gravity_off") == 0)
	GameState.record_clear("stage10", false, 0.0)
	_check("items: second stage10 clear gives no reward", GameState.item_count("fuel_boost") == 2)
	for kv in [["gravity_up", 2], ["gravity_down", 1], ["gravity_off", 2], ["gravity_invert", 1], ["ability_off", 3]]:
		GameState.set_item_count(kv[0], kv[1])
	await _check_ship_items()
	# 키보드 모드 준비 단계에서 StageBase.arm_item으로 건다(T20 UI가 부를 경로).
	GameState.goto_stage("stage10")
	var st := await _wait_scene("Stage10")
	await get_tree().physics_frame
	await _check_item_ui(st)
	_check("items: arm in prep (planet down ok, goal refused, 2nd down refused, up ok)", not st.launched
		and st.arm_item("Planet", "gravity_down") and not st.arm_item("Goal", "gravity_up")
		and not st.arm_item("BlackHole", "gravity_down") and GameState.available_count("stage10", "gravity_down") == 0
		and st.arm_item("BlackHole", "gravity_up") and GameState.available_count("stage10", "gravity_up") == 1)
	st.disarm_item("BlackHole")
	_check("items: disarm; stage applies planet x0.5", st.items == {"Planet": "gravity_down"}
		and GameState.armed_items("stage10") == {"Planet": "gravity_down"}
		and is_equal_approx(st._item_mult.get(st.get_node("Planet"), 1.0), 0.5))
	# T36: 능력 무효는 능력 행성에만 — 보통 행성은 거절하고 HUD가 이유를 말한다.
	if GameState.item_count("ability_off") > 0:
		var hud10 := st.get_node("HUD")
		hud10._item_buttons["ability_off"].pressed.emit()
		await get_tree().process_frame
		await _click_world(st, st.get_node("BlackHole").global_position + Vector2(10, 0))
		_check("unit3: ability_off refused on non-ability body, hint says why", not st.arm_item("Planet", "ability_off")
			and not st.items.has("BlackHole") and str(hud10._hint_override) == tr("UI_ITEM_ONLY_ABILITY") % tr("ITEM_ABILITY_OFF"))  # T42: 구름도 대상
		await _tap(KEY_ESCAPE)
	# 걸고 R → 해법 대신 [0,30]을 꽂아 실패시킨다.
	_inject_target = "Stage10"
	_inject_sol = PackedInt32Array([0, 30])
	get_tree().node_added.connect(_on_node_added)
	GameState.restart_stage()
	await _wait_reload(st.get_instance_id())
	st = await _wait_scene("Stage10")
	_check("items: R keeps armed item (before fail)", st.items == {"Planet": "gravity_down"})
	var res := [""]
	st.stage_cleared.connect(func(s: bool, _f: float) -> void: res[0] = "WIN star=%s" % s)
	st.stage_failed.connect(func(r: String) -> void: res[0] = "FAIL(%s)" % r)
	while res[0] == "" and st.frame < 3000:
		await get_tree().physics_frame
	print("[FLOW] items: stage10 down [0,30] %s" % res[0])
	_check("items: armed + fail keeps count and arming", res[0] == "FAIL(MAP_OUT)" and GameState.item_count("gravity_down") == 1
		and GameState.armed_items("stage10") == {"Planet": "gravity_down"} and not st.arm_item("Planet", "gravity_up"))
	_inject_sol = PackedInt32Array([0, 50])
	get_tree().node_added.connect(_on_node_added)
	GameState.restart_stage()
	await _wait_reload(st.get_instance_id())
	st = await _wait_scene("Stage10")
	_check("items: R keeps armed item", st.items == {"Planet": "gravity_down"} and GameState.item_count("gravity_down") == 1)
	res[0] = ""
	st.stage_cleared.connect(func(s: bool, _f: float) -> void: res[0] = "WIN star=%s" % s)
	st.stage_failed.connect(func(r: String) -> void: res[0] = "FAIL(%s)" % r)
	while res[0] == "" and st.frame < 3000:
		await get_tree().physics_frame
	print("[FLOW] items: stage10 down [0,50] %s" % res[0])
	var disk := ConfigFile.new()
	disk.load(GameState.SAVE_PATH)
	_check("items: clear consumes (down 1->0, up stays 2), disarms, saved", res[0].begins_with("WIN") and GameState.item_count("gravity_down") == 0
		and GameState.item_count("gravity_up") == 2 and GameState.armed_items("stage10").is_empty()
		and disk.get_value(GameState.sec("inventory"), "gravity_down", -1) == 0 and disk.get_value(GameState.sec("inventory"), "gravity_up", -1) == 2)
	_check("items: count 0 cannot be armed", not GameState.arm_item("stage10", "Planet", "gravity_down"))
	GameState.arm_item("stage10", "Planet", "gravity_up")
	GameState.goto_stage_select()
	_check("items: leaving stage clears arming", GameState.armed_items("stage10").is_empty())
	if GameState.item_count("gravity_off") > 0:
		await _wait_scene("StageSelect")
		await _check_items_unit2()
	# T43: 조건 없이 부른다(보상이 없으면 첫 검사가 FAIL — 조용히 빠지지 않게).
	await _check_items_unit3()
	_inject_sol = PackedInt32Array()
	_inject_target = "Stage1"


## T56: 우주선 아이템(연료 1.5배·보호막)을 Stage 10 준비 단계에서 버튼·숫자 키로 바로 걸고 푼다 → 천체 아이템과 함께 → 클리어 때 하나씩 소모.
func _check_ship_items() -> void:
	GameState.goto_stage("stage10")
	var st := await _wait_scene("Stage10")
	await get_tree().physics_frame
	var hud := st.get_node("HUD")
	var base_fuel: float = st.fuel_seconds
	_check("ship: bar has fuel_boost/shield buttons (icon + count, keys after body items)", hud._item_buttons.has("fuel_boost")
		and hud._item_buttons.has("shield") and str(hud._item_buttons["shield"].text).begins_with("×")
		and hud._item_keys.find("shield") == hud._item_keys.size() - 1)
	hud._item_buttons["fuel_boost"].pressed.emit()
	await get_tree().process_frame
	_check("ship: button arms fuel_boost -> tank x1.5, 1 left", st.has_ship_item("fuel_boost")
		and is_equal_approx(st.ship.fuel_max, base_fuel * 1.5) and is_equal_approx(st.ship.fuel_remaining, base_fuel * 1.5)
		and GameState.available_count("stage10", "fuel_boost") == 1 and hud._selected == "")
	hud._item_buttons["fuel_boost"].pressed.emit()
	await get_tree().process_frame
	_check("ship: press again disarms -> tank back", not st.has_ship_item("fuel_boost") and is_equal_approx(st.ship.fuel_max, base_fuel))
	await _tap((KEY_1 + hud._item_keys.find("shield")) as Key)
	_check("ship: shield key arms shield (READY)", st.has_ship_item("shield") and st.shield_state == st.Shield.READY)
	hud._item_buttons["fuel_boost"].pressed.emit()
	await get_tree().process_frame
	_check("ship: both ship items + body item together", st.arm_item("Planet", "gravity_up") and st.has_ship_item("fuel_boost")
		and st.has_ship_item("shield") and st.items.size() == 3)
	GameState.record_clear("stage10", false, 0.0)
	_check("ship: clear consumes one each (fuel 2->1, shield 2->1, up 2->1)", GameState.item_count("fuel_boost") == 1
		and GameState.item_count("shield") == 1 and GameState.item_count("gravity_up") == 1)
	GameState.set_item_count("gravity_up", 2)
	GameState.goto_stage_select()
	await _wait_scene("StageSelect")


## T29: Stage 15 보상(제거 2·역중력 1)을 Stage 11 펄서에 건다. 키 3 → Tab → 3(제거, ×0) → 버튼 4 → 펄서 클릭(역중력으로 바꿈, ×−1)
## → 클리어 기록 때 역중력만 소모(1→0), 제거는 그대로 2.
func _check_items_unit2() -> void:
	GameState.goto_stage("stage11")
	var st := await _wait_scene("Stage11")
	await get_tree().physics_frame
	var hud := st.get_node("HUD")
	var pulsar := st.get_node("Pulsar") as Node2D
	_check("unit2: 4+ compact buttons, hint lists names", hud._item_buttons.size() >= 4 and hud._item_compact
		and str(hud._item_buttons["gravity_off"].text) == "×2" and str(hud._item_hint.text).contains(tr("ITEM_GRAVITY_INVERT_SHORT")))
	await _tap(KEY_3)
	await _tap(KEY_TAB)
	_check("unit2: key 3 selects off, cursor on Pulsar", hud._selected == "gravity_off" and hud._targets[hud._cursor] == pulsar)
	await _tap(KEY_3)
	_check("unit2: pulsar off armed (x0), ring uses pulsar body radius", st.items == {"Pulsar": "gravity_off"}
		and is_equal_approx(st._item_mult.get(pulsar, 1.0), 0.0) and is_equal_approx(hud._marks[pulsar].body_radius, BodyClass.PULSAR["body"])
		and str(hud._item_buttons["gravity_off"].text) == "×1")
	hud._item_buttons["gravity_invert"].pressed.emit()
	await get_tree().process_frame
	await _click_world(st, pulsar.global_position + Vector2(8, 0))
	_check("unit2: click swaps pulsar to invert (x-1), off back to 2", st.items == {"Pulsar": "gravity_invert"}
		and is_equal_approx(st._item_mult.get(pulsar, 1.0), -1.0) and GameState.available_count("stage11", "gravity_off") == 2
		and hud._marks[pulsar].item == "gravity_invert")
	GameState.record_clear("stage11", false, 0.0)
	_check("unit2: clear consumes invert 1->0, off stays 2", GameState.item_count("gravity_invert") == 0
		and GameState.item_count("gravity_off") == 2 and GameState.armed_items("stage11").is_empty())
	print("[FLOW] unit2 items: off=%d invert=%d" % [GameState.item_count("gravity_off"), GameState.item_count("gravity_invert")])
	GameState.goto_stage_select()
	await _wait_scene("StageSelect")


## T36: Stage 20 보상(능력 무효 3)을 Stage 20의 두 능력 행성에 건다. 키(커서 = IcePlanet) → 키(걸기) → 화염 클릭(둘 다) → 얼음 다시 클릭(해제)
## → R 유지 → 늦게 밀기 [178,224](화염 켬 = HEAT, 무효 = WIN) → 클리어 때 1개 소모.
func _check_items_unit3() -> void:
	_check("unit3: ability_off=3, last body item in bar order (ship items after)", GameState.item_count("ability_off") == 3
		and GameState.shown_items().slice(-3) == ["ability_off", "fuel_boost", "shield"])
	GameState.goto_stage("stage20")
	var st := await _wait_scene("Stage20")
	await get_tree().physics_frame
	var hud := st.get_node("HUD")
	var ice := st.get_node("IcePlanet") as Node2D
	var fire := st.get_node("Planet") as Node2D
	var k: int = hud._item_keys.find("ability_off")
	var key := (KEY_1 + k) as Key
	_check("unit3: %d compact buttons, ability_off key %d x3, hint names it" % [hud._item_buttons.size(), k + 1], hud._item_compact
		and str(hud._item_buttons["ability_off"].text) == "×3" and str(hud._item_hint.text).contains(tr("ITEM_ABILITY_OFF_SHORT")))
	await _tap(key)
	# 고르면 커서가 첫 대상(x 순 = IcePlanet)에 온다.
	_check("unit3: key selects ability_off, cursor on IcePlanet", hud._selected == "ability_off" and hud._targets[hud._cursor] == ice)
	await _tap(key)
	_check("unit3: ice armed -> ability off, gravity x1, fire still on", st.items == {"IcePlanet": "ability_off"}
		and not ice.ability_on and fire.ability_on and is_equal_approx(st._item_mult.get(ice, 0.0), 1.0)
		and hud._marks[ice].item == "ability_off")
	await _click_world(st, fire.global_position + Vector2(8, 0))
	_check("unit3: click arms fire too (2 used)", st.items.size() == 2 and not fire.ability_on
		and GameState.available_count("stage20", "ability_off") == 1)
	await _click_world(st, ice.global_position + Vector2(4, 0))
	_check("unit3: click ice again disarms -> ability back on", st.items == {"Planet": "ability_off"} and ice.ability_on and not fire.ability_on)
	_inject_target = "Stage20"
	_inject_sol = PackedInt32Array([179, 219])
	get_tree().node_added.connect(_on_node_added)
	GameState.restart_stage()
	await _wait_reload(st.get_instance_id())
	st = await _wait_scene("Stage20")
	_check("unit3: R keeps fire ability off", st.items == {"Planet": "ability_off"} and not st.get_node("Planet").ability_on
		and st.get_node("IcePlanet").ability_on)
	var heat_at_finale := [-1.0]
	st.finale_started.connect(func() -> void: heat_at_finale[0] = st.heat)
	var res := [""]
	st.stage_cleared.connect(func(s: bool, _f: float) -> void: res[0] = "WIN star=%s" % s)
	st.stage_failed.connect(func(r: String) -> void: res[0] = "FAIL(%s)" % r)
	while res[0] == "" and st.frame < 3000:
		await get_tree().physics_frame
	print("[FLOW] unit3: stage20 fire off late push [179,219] %s heat=%.2f heat_at_finale=%.2f" % [res[0], st.heat, heat_at_finale[0]])
	# T117([T105]): Stage 20 피날레(T96s3)의 화염·얼음 S 쌍이 열을 준다 → 피날레 들어가는 순간까지 열 0이면 된다.
	_check("unit3: late push wins with fire off (no heat before finale), clear consumes 3->2", res[0].begins_with("WIN") and is_zero_approx(heat_at_finale[0])
		and GameState.item_count("ability_off") == 2 and GameState.armed_items("stage20").is_empty())
	_inject_sol = PackedInt32Array()
	GameState.goto_stage_select()
	await _wait_scene("StageSelect")


## T20: 준비 단계 HUD 아이템 바를 키·마우스로 조작한다. 끝나면 Planet에 중력 약화가 걸려 있다(뒤 검사가 그대로 이어 쓴다: R 유지 → 클리어 소모).
func _check_item_ui(st: Node) -> void:
	var hud := st.get_node("HUD")
	# T29: Stage 15 보상까지 받았으면 4종(표 순서, 숫자 키 1·2 = 강화·약화 그대로) + 압축 버튼.
	var n_items := GameState.shown_items().size()
	var n_body := GameState.shown_items().filter(func(it: String) -> bool: return not GameState.is_ship_item(it)).size()
	_check("ui: item bar shown with inventory (%d buttons, keys up/down first)" % n_items, hud._items_on and hud._item_buttons.size() == n_items
		and hud._item_keys.slice(0, 2) == ["gravity_up", "gravity_down"] and hud._item_compact == (n_body > 2)
		and str(hud._item_buttons["gravity_up"].text).ends_with("×2") and str(hud._item_buttons["gravity_down"].text).ends_with("×1"))
	var planet := st.get_node("Planet") as Node2D
	var bh := st.get_node("BlackHole") as Node2D
	# 키보드: 2(약화 선택) → Tab으로 Planet까지 → 2(걸기).
	await _tap(KEY_2)
	_check("ui: key 2 selects down, cursor on first target", hud._selected == "gravity_down" and hud._cursor == 0)
	for i in hud._targets.find(planet):
		await _tap(KEY_TAB)
	_check("ui: tab moves cursor to Planet", hud._cursor == hud._targets.find(planet) and hud._marks[planet].cursor)
	await _tap(KEY_2)
	_check("ui: key arms Planet down, last one -> selection cleared, ring shown, button x0", st.items == {"Planet": "gravity_down"}
		and hud._selected == "" and hud._marks[planet].item == "gravity_down" and str(hud._item_buttons["gravity_down"].text).ends_with("×0"))
	# 마우스: 버튼 1(강화) → BlackHole 클릭(걸기) → 다시 클릭(같은 아이템 = 해제).
	hud._item_buttons["gravity_up"].pressed.emit()
	await get_tree().process_frame
	_check("ui: button selects up", hud._selected == "gravity_up")
	await _click_world(st, bh.global_position + Vector2(10, 0))
	_check("ui: click arms BlackHole up", st.items.get("BlackHole", "") == "gravity_up" and hud._marks[bh].item == "gravity_up")
	await _click_world(st, bh.global_position)
	_check("ui: click again disarms", not st.items.has("BlackHole") and hud._marks[bh].item == "")
	# 빈 곳: 화면 위 가운데(오른쪽 아래는 출발 버튼이라 누르면 출발해 버린다).
	await _click_world(st, Vector2(600, 150))
	_check("ui: click on empty space changes nothing", st.items == {"Planet": "gravity_down"} and not st.launched)
	await _tap(KEY_ESCAPE)
	_check("ui: Esc cancels selection, stays in stage", hud._selected == "" and get_tree().current_scene == st)
	await _tap(KEY_2)
	_check("ui: count 0 item cannot be selected", hud._selected == "" and hud._hint_override != "")
	print("[FLOW] ui: items=%s" % st.items)


func _tap(code: Key) -> void:
	_key(code, true)
	await get_tree().process_frame
	_key(code, false)
	await get_tree().process_frame


func _click_world(st: Node, world: Vector2) -> void:
	var screen: Vector2 = st.get_viewport().get_canvas_transform() * world
	for pressed in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = MOUSE_BUTTON_LEFT
		e.pressed = pressed
		e.position = screen
		e.global_position = screen
		_send_mouse(e)
		await get_tree().process_frame


## 2차 공통 주의점 3: 1차 형식(stars 1~3) 저장 파일을 읽으면 cleared=true, star=false로 옮기고 해금이 유지된다.
func _check_migration() -> void:
	var old := ConfigFile.new()
	old.set_value("stage1", "stars", 2)
	old.set_value("stage1", "best_fuel", 0.5)
	old.set_value("stage2", "stars", 1)
	old.save(GameState.SAVE_PATH)
	GameState.load_progress()
	var disk := ConfigFile.new()
	disk.load(GameState.SAVE_PATH)
	_check("migrate: old stars -> cleared, no star, slot3 unlocked, best kept",
		GameState.is_cleared("stage1") and GameState.is_cleared("stage2") and not GameState.has_star("stage1")
		and GameState.is_slot_unlocked(2) and not GameState.is_slot_unlocked(3) and GameState.total_stars() == 0
		and is_equal_approx(GameState.get_best_fuel("stage1"), 0.5)
		and not disk.has_section_key(GameState.sec("stage1"), "stars") and disk.get_value(GameState.sec("stage1"), "cleared", false) == true)


## T105: 은하 구분 전 형식(섹션 = "stage1", "inventory")을 읽으면 "milkyway/…"로 옮기고, 진행도·별·기록·인벤토리가 남는다.
func _check_galaxy_migration() -> void:
	var old := ConfigFile.new()
	old.set_value("stage1", "cleared", true)
	old.set_value("stage1", "star", true)
	old.set_value("stage1", "best_fuel", 0.4)
	old.set_value("stage1", "attempts", 3)
	old.set_value("stage2", "cleared", true)
	old.set_value("inventory", "gravity_up", 2)
	old.set_value("inventory", "shield", 0)
	old.save(GameState.SAVE_PATH)
	GameState.load_progress()
	var disk := ConfigFile.new()
	disk.load(GameState.SAVE_PATH)
	_check("galaxy migrate: old sections -> milkyway/*, progress·star·stats·inventory kept, slot3 unlocked",
		GameState.is_cleared("stage1") and GameState.has_star("stage1") and GameState.is_cleared("stage2")
		and is_equal_approx(GameState.get_best_fuel("stage1"), 0.4) and GameState.get_stat("stage1", "attempts") == 3.0
		and GameState.is_slot_unlocked(2) and not GameState.is_slot_unlocked(3) and GameState.total_stars() == 1
		and GameState.item_count("gravity_up") == 2 and GameState.shown_items() == ["gravity_up", "shield"]
		and not disk.has_section("stage1") and not disk.has_section("inventory")
		and disk.get_value("milkyway/stage1", "star", false) == true and disk.get_value("milkyway/inventory", "gravity_up", 0) == 2)


## 씬 재로드(R)가 끝날 때까지 기다린다. 옛 씬은 해제되므로 객체 대신 instance id로 비교한다.
func _wait_reload(old_id: int) -> void:
	while get_tree().current_scene == null or get_tree().current_scene.get_instance_id() == old_id:
		await get_tree().process_frame


func _key(code: Key, pressed: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.physical_keycode = code
	e.pressed = pressed
	Input.parse_input_event(e)


## 게임 좌표의 마우스 입력을 창 좌표로 바꿔 보낸다(창을 키우면 화면도 커진다, 2026-12-29).
func _send_mouse(e: InputEventMouse) -> void:
	Input.parse_input_event(e.xformed_by(get_viewport().get_screen_transform()))


func _mouse_left(pressed: bool, at := Vector2(576, 12)) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.position = at
	e.global_position = e.position
	e.pressed = pressed
	_send_mouse(e)


func _check(what: String, cond: bool) -> void:
	print("[FLOW] %s %s" % ["PASS" if cond else "FAIL", what])
	_ok = _ok and cond


## 물리 프레임(초당 60)으로 센다: 화면 프레임으로 세면 주사율 높은 모니터에서 먼저 포기한다(크레딧 빨리 감기 약 5.2초).
func _wait_scene(root_name: String) -> Node:
	var until := Engine.get_physics_frames() + 600
	while Engine.get_physics_frames() < until:
		await get_tree().process_frame
		var s := get_tree().current_scene
		if s and s.name == root_name and s.is_node_ready():
			return s
	_check("scene %s loaded" % root_name, false)
	return null


## 선택 화면의 보이는 첫 칸(칸 높이 150; 페이지 화살표 96·메뉴 버튼 40은 거른다).
func _first_cell() -> Button:
	for b in get_tree().current_scene.find_children("*", "Button", true, false):
		if (b as Button).visible and (b as Button).custom_minimum_size.y >= 100:
			return b
	return null


func _first_button(n: Node) -> Button:
	for b in n.find_children("*", "Button", true, false):
		if (b as Button).visible and (b as Button).custom_minimum_size.y >= 40:
			return b
	return null


## 구조 보상(INBOX 2026-12-21 10:55 · 2026-12-22 18:15): 표(Rescues.LIST)의 구조 칸마다 처음 구조 = 표의 우주선 아이템 1개
## + 행성 아이템(bonus) 1개 + 클리어 패널 줄(아이템 이름 둘),
## 같은 칸을 다시 구조하면 아이템 없음, 도감 화면이 구한 만큼 열리고 나머지는 실루엣.
func _check_rescue() -> void:
	var inv := GameState.sec(GameState.INVENTORY_SECTION)
	var keep := {}
	for item in GameState.ITEMS:
		if GameState._cfg.has_section_key(inv, item):
			keep[item] = GameState.item_count(item)
			GameState._cfg.erase_section_key(inv, item)
	var want := {}
	for item in GameState.ITEMS:
		want[item] = 0
	var n := 0
	for r in GameState.Rescues.LIST:
		if r.stage == "":
			continue
		if not RESCUE_RUNS.has(r.stage):
			_check("rescue: %s has a rescue run in FlowRunner" % r.stage, false)
			continue
		want[r.item] += GameState.Rescues.ITEM_N
		want[r.bonus] += GameState.Rescues.BONUS_N
		n += 1
		var st := await _rescue_run(r.stage)
		var hud: Node = st.get_node("HUD")
		_check("rescue: %s first rescue gives %s x2 + %s x1 (counts %d, %d)" % [r.stage, r.item, r.bonus, want[r.item], want[r.bonus]],
			st.rescued and GameState.last_rescue.get("item", "") == r.item and GameState.last_rescue.get("bonus", "") == r.bonus
			and GameState.item_count(r.item) == want[r.item] and GameState.item_count(r.bonus) == want[r.bonus]
			and GameState.rescue_count() == n and _has_label(hud, tr("UI_RESCUED") % tr(r.name))
			and _has_label(hud, tr("UI_RESCUE_ITEM") % [tr(GameState.ITEMS[r.bonus].name), GameState.Rescues.BONUS_N]))
	var again := await _rescue_run("stage71")
	_check("rescue: second rescue of stage71 gives nothing", again.rescued
		and GameState.last_rescue == {"index": 0, "item": "", "bonus": ""}
		and GameState.item_count("gravity_invert") == want.gravity_invert and GameState.item_count("shield") == want.shield and _has_label(again.get_node("HUD"), tr("UI_RESCUE_AGAIN")))
	GameState.goto_rescue_book()
	var book := await _wait_scene("RescueBook")
	var shades := 0
	for c in book._cards:
		shades += 1 if _has_label(c, "???") else 0
	for i in 12:
		var bslot := GameState.slot_of(GameState.Rescues.LIST[i].stage)
		if not book._is_saved(i) and not GameState.is_slot_unlocked(bslot):
			book._show_info(i)
			_check("rescue: locked stage number hidden in log (no. %d)" % (i + 1), book._p_info.text.contains("???")
				and not book._p_info.text.contains(str(bslot + 1)))
			break
	_check("rescue: log shows %d creatures, %d silhouettes" % [n, 12 - n], book._cards.size() == 12 and shades == 12 - n)
	for item in want:
		if GameState._cfg.has_section_key(inv, item):
			GameState._cfg.erase_section_key(inv, item)
		if keep.has(item):
			GameState.set_item_count(item, keep[item])
	GameState._cfg.save(GameState.SAVE_PATH)


func _rescue_run(id: String) -> Node:
	var path: String = GameState.STAGES[GameState.stage_index(id)].path
	_inject_target = path.get_file().get_basename()
	_inject_sol = PackedInt32Array(RESCUE_RUNS[id].thrust)
	_inject_launch = RESCUE_RUNS[id].launch
	get_tree().node_added.connect(_on_node_added)
	GameState.goto_menu()
	await _wait_scene("StartScreen")
	GameState.goto_stage(id)
	var st := await _wait_scene(_inject_target)
	var res := [""]
	st.stage_cleared.connect(func(_s: bool, _f: float) -> void: res[0] = "WIN")
	st.stage_failed.connect(func(r: String) -> void: res[0] = "FAIL(%s)" % r)
	while res[0] == "" and st.frame < 7200:
		await get_tree().physics_frame
	await get_tree().process_frame
	print("[FLOW] rescue %s %s rescued=%s last=%s" % [id, res[0], st.rescued, GameState.last_rescue])
	_inject_sol = PackedInt32Array()
	_inject_launch = -1
	return st


func _has_label(n: Node, text: String) -> bool:
	for l in n.find_children("*", "Label", true, false):
		if (l as Label).text == text:
			return true
	return false


## T48: 큰 맵 카메라(BigMapTest 2304×972, STAGES 밖 테스트 씬). 전체 보기 배율, 휠 확대(마우스 아래 점 유지),
## 확대·이동 상태에서 클릭 걸기, 방향키·드래그 이동 한계, F 전체 보기, Goal 화살표, 출발 뒤 따라가기, R = 전체 보기.
func _check_big_map() -> void:
	var had_up := GameState._cfg.has_section_key(GameState.sec(GameState.INVENTORY_SECTION), "gravity_up")
	var prev_up := GameState.item_count("gravity_up")
	# 2개 이상: 하나를 건 뒤에도 선택이 남아 같은 아이템 클릭 = 해제를 볼 수 있다.
	GameState.set_item_count("gravity_up", prev_up + 2)
	var st := _open_scene(BIG_MAP_SCENE)
	await get_tree().physics_frame
	await get_tree().process_frame
	var cam := st.get_node_or_null("StageCamera") as StageCamera
	var hud := st.get_node("HUD")
	var arrow := st.get_node("GoalArrowLayer/GoalArrow") as GoalArrow
	var vp: Vector2 = st.get_viewport_rect().size
	var b: Rect2 = st.world_bounds
	var fit := minf(vp.x / b.size.x, vp.y / b.size.y)
	_check("bigmap: StageCamera current, ship camera off", cam != null and cam.is_current()
		and not (st.ship.get_node("Camera2D") as Camera2D).enabled and st.is_big_map())
	if cam == null:
		return
	print("[FLOW] bigmap: fit zoom=%.3f rect=%s" % [cam.zoom.x, cam.visible_rect()])
	_check("bigmap: starts at fit view %.3f (whole map visible), look hint, no goal arrow" % fit,
		is_equal_approx(cam.zoom.x, fit) and cam.visible_rect().grow(0.5).encloses(b) and hud._look_hint != null and not arrow.showing)
	var planet := st.get_node("Planet") as Node2D
	var scr: Vector2 = st.get_viewport().get_canvas_transform() * planet.global_position
	for i in 12:
		_wheel(scr, MOUSE_BUTTON_WHEEL_UP)
		await get_tree().process_frame
	await get_tree().process_frame
	_check("bigmap: wheel zooms in, stops at 1.0", is_equal_approx(cam.zoom.x, 1.0))
	# 마우스 아래 점 유지: 맵 높이가 보이는 높이보다 작으면(낮은 배율) 세로는 가운데로 묶이므로, 묶이지 않는 배율에서 본다.
	scr = st.get_viewport().get_canvas_transform() * planet.global_position
	_wheel(scr, MOUSE_BUTTON_WHEEL_DOWN)
	await get_tree().process_frame
	await get_tree().process_frame
	var scr2: Vector2 = st.get_viewport().get_canvas_transform() * planet.global_position
	print("[FLOW] bigmap: wheel out zoom=%.3f planet screen %s -> %s" % [cam.zoom.x, scr, scr2])
	_check("bigmap: wheel keeps the point under the mouse", is_equal_approx(cam.zoom.x, 1.0 / StageCamera.ZOOM_STEP) and scr2.distance_to(scr) < 1.0)
	_wheel(scr2, MOUSE_BUTTON_WHEEL_UP)
	await get_tree().process_frame
	await get_tree().process_frame
	# 확대 상태에서 클릭 걸기(T48 수용 기준): 강화 선택 → Planet 클릭.
	hud._item_buttons["gravity_up"].pressed.emit()
	await get_tree().process_frame
	await _click_world(st, planet.global_position + Vector2(12, 0))
	_check("bigmap: click arms Planet while zoomed", st.items == {"Planet": "gravity_up"})
	_key(KEY_LEFT, true)
	_key(KEY_UP, true)
	for i in 90:
		await get_tree().physics_frame
	_key(KEY_LEFT, false)
	_key(KEY_UP, false)
	await get_tree().process_frame
	var r := cam.visible_rect()
	print("[FLOW] bigmap: after arrows rect=%s arrow=%s" % [r, arrow.showing])
	_check("bigmap: arrow keys stop at top-left edge", r.position.distance_to(b.position) < 0.5 and arrow.showing)
	var mm := InputEventMouseMotion.new()
	mm.button_mask = MOUSE_BUTTON_MASK_RIGHT
	mm.position = vp * 0.5
	mm.relative = Vector2(-5000, -5000)
	_send_mouse(mm)
	await get_tree().process_frame
	await get_tree().process_frame
	r = cam.visible_rect()
	print("[FLOW] bigmap: after drag rect=%s" % r)
	_check("bigmap: drag stops at bottom-right edge", r.end.distance_to(b.end) < 0.5)
	await _tap(KEY_F)
	_check("bigmap: F = fit view again", is_equal_approx(cam.zoom.x, fit) and cam.position.distance_to(b.get_center()) < 0.5)
	await _click_world(st, planet.global_position)
	_check("bigmap: click at fit view hits same Planet (toggle off)", st.items.is_empty() and not st.launched)
	st.launch()
	for i in StageCamera.FOLLOW_BLEND_FRAMES + 1:
		await get_tree().physics_frame
	var tgt := cam.clamp_center(st.ship.global_position, 1.0)
	print("[FLOW] bigmap: launch +%d zoom=%.3f cam=%s target=%s" % [StageCamera.FOLLOW_BLEND_FRAMES + 1, cam.zoom.x, cam.position, tgt])
	_check("bigmap: launch -> zoom 1.0 + following ship within 0.5s, look hint gone", is_equal_approx(cam.zoom.x, 1.0)
		and cam.position.distance_to(tgt) < 20.0 and hud._look_hint == null)
	var old_id := st.get_instance_id()
	await _tap(KEY_R)
	await _wait_reload(old_id)
	st = get_tree().current_scene
	await get_tree().physics_frame
	await get_tree().process_frame
	cam = st.get_node_or_null("StageCamera") as StageCamera
	_check("bigmap: R -> prep fit view", cam != null and not st.launched and is_equal_approx(cam.zoom.x, fit))
	GameState.clear_armed()
	if had_up:
		GameState.set_item_count("gravity_up", prev_up)
	else:
		GameState._cfg.erase_section_key(GameState.sec(GameState.INVENTORY_SECTION), "gravity_up")
		GameState._cfg.save(GameState.SAVE_PATH)
	GameState.goto_stage_select()
	await _wait_scene("StageSelect")


## T96f: Goal이 HUD에 가려지면 화살표. Stage 1(Goal 안 가려짐) → 화살표 없음 → Goal을 출발 패널 밑으로 옮기면
## 준비 단계 가림 화살표(촉은 패널 밖) → 출발하면 꺼짐 → 비행 중 왼쪽 위 글자 밑이면 다시 켜짐.
func _check_goal_cover() -> void:
	var st := _open_scene("res://scenes/stages/stage1/Stage1.tscn")
	await get_tree().physics_frame
	await get_tree().process_frame
	await get_tree().process_frame
	var hud := st.get_node("HUD")
	var arrow := st.get_node("GoalArrowLayer/GoalArrow") as GoalArrow
	_check("goal cover: stage1 prep, goal visible -> no arrow", not arrow.showing)
	var inv := st.get_viewport().get_canvas_transform().affine_inverse()
	var dock: Rect2 = (hud._prep as Control).get_global_rect()
	st.goal.global_position = inv * dock.get_center()
	await get_tree().process_frame
	await get_tree().process_frame
	print("[FLOW] goal cover: dock=%s tip=%s dir=%s" % [dock, arrow._tip, arrow._dir])
	_check("goal cover: goal under launch panel -> arrow outside panel", arrow.showing and arrow.covered
		and not dock.has_point(arrow._tip))
	st.launch()
	await get_tree().physics_frame
	await get_tree().process_frame
	await get_tree().process_frame
	_check("goal cover: launch -> panel gone, arrow off", hud._prep == null and not arrow.showing)
	var top: Rect2 = (hud._top_box as Control).get_global_rect()
	st.goal.global_position = st.get_viewport().get_canvas_transform().affine_inverse() * top.get_center()
	await get_tree().process_frame
	await get_tree().process_frame
	_check("goal cover: in flight under top-left text -> arrow stays", arrow.showing and arrow.covered and not top.has_point(arrow._tip))
	GameState.goto_stage_select()
	await _wait_scene("StageSelect")


const BIG_MAP_SCENE := "res://scenes/tests/BigMapTest.tscn"


## STAGES 밖 테스트 씬을 현재 씬으로 연다(씬 전환 규칙 C7: change_scene을 쓰지 않고 직접 붙인다).
func _open_scene(path: String) -> Node:
	var old := get_tree().current_scene
	var st := (load(path) as PackedScene).instantiate()
	get_tree().root.add_child(st)
	get_tree().current_scene = st
	if old:
		old.queue_free()
	return st


func _wheel(screen: Vector2, button: MouseButton) -> void:
	for pressed in [true, false]:
		var e := InputEventMouseButton.new()
		e.button_index = button
		e.pressed = pressed
		e.position = screen
		e.global_position = screen
		_send_mouse(e)
