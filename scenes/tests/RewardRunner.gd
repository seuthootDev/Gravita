extends Node

## 보상·황도 12궁·스킨·펫의 빠른 시험(설계 docs/superpowers/specs/2026-12-28-rewards-zodiac-skins-design.md).
## 실행(저장 파일을 지우므로 APPDATA를 따로 둔다): godot --headless --fixed-fps 60 --path . res://scenes/tests/RewardRunner.tscn [-- 묶음 이름...]
## 출력: [REWARD] PASS/FAIL …, 마지막 줄 [REWARD] DONE ok=<bool>.

var _ok := true


func _ready() -> void:
	get_tree().current_scene = null
	GameState.dev_unlock_all = false
	await get_tree().process_frame
	var only := OS.get_cmdline_user_args()
	for part in ["rescue", "zodiac", "zodiac2", "zodiac3", "sign_rules", "sign_card"]:
		if only.is_empty() or part in only:
			GameState.replay_mode = false
			GameState.reset_progress()
			await call("_t_" + part)
	GameState.reset_progress()
	print("[REWARD] DONE ok=%s" % _ok)
	get_tree().quit(0 if _ok else 1)


func _check(what: String, ok: bool) -> void:
	_ok = _ok and ok
	print("[REWARD] %s %s" % ["PASS" if ok else "FAIL", what])


# --- 구조 보상 ---------------------------------------------------------------

func _t_rescue() -> void:
	var R := GameState.Rescues
	var sum := {}
	for r in R.LIST:
		sum[r.item] = int(sum.get(r.item, 0)) + R.ITEM_N
		sum[r.bonus] = int(sum.get(r.bonus, 0)) + R.BONUS_N
		_check("rescue %s gives two different items" % r.stage, r.item != r.bonus)
	_check("rescue totals %s" % sum, sum == {"gravity_invert": 6, "shield": 6, "gravity_off": 5, "fuel_boost": 6,
		"gravity_up": 5, "gravity_down": 4, "ability_off": 4})
	GameState.record_rescue("stage71")
	_check("stage71 first rescue: invert 2 + shield 1", GameState.item_count("gravity_invert") == 2 and GameState.item_count("shield") == 1)
	GameState.record_rescue("stage71")
	_check("stage71 again: nothing more", GameState.item_count("gravity_invert") == 2 and GameState.item_count("shield") == 1)


# --- 황도 12궁 ---------------------------------------------------------------

func _t_zodiac() -> void:
	await _signs(0, 4)


func _t_zodiac2() -> void:
	await _signs(4, 8)


func _t_zodiac3() -> void:
	await _signs(8, 12)


## 저장된 닿는 조작으로는 찾고, 저장된 일반·별 해법으로는 찾지 않고 그대로 이긴다.
func _signs(from: int, to: int) -> void:
	var reach: Array = JSON.parse_string(FileAccess.get_file_as_string("res://docs/tasks/zodiac-reach.json"))
	_check("reach list = table size", reach.size() == GameState.Zodiac.LIST.size())
	for k in range(from, to):
		var r: Dictionary = reach[k]
		var z: Dictionary = GameState.Zodiac.LIST[k]
		var id: String = z.stage
		_check("%s table matches the measured spot" % id, id == "stage%d" % int(r.stage) and z.key == r.sign and z.at == Vector2(r.at[0], r.at[1]))
		var path: String = GameState.STAGES[GameState.stage_index(id)].path
		var p: Node = load(path).instantiate()
		var sols := [[p.solution_thrust, p.launch_frame]]
		if p.star_solution_thrust.size() > 0:
			sols.append([p.star_solution_thrust, p.star_launch_frame])
		p.free()
		for s in sols:
			var o := await _fly(path, s[0], s[1])
			_check("%s stored solution still wins, no sign (%s)" % [id, o], o.end == "WIN" and not GameState.has_sign(id))
		var before := GameState.sign_count()
		var a := await _fly(path, PackedInt32Array(r.thrust), int(r.launch))
		_check("%s reach input finds the sign (%s)" % [id, a], a.end == "SIGN" and a.events == 1 and GameState.has_sign(id) and GameState.sign_count() == before + 1)
		var again := await _fly(path, PackedInt32Array(r.thrust), int(r.launch))
		_check("%s found sign does not stop the flight again (%s)" % [id, again], again.end != "SIGN")


func _t_sign_rules() -> void:
	var r: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://docs/tasks/zodiac-reach.json"))[2]
	var path: String = GameState.STAGES[GameState.stage_index("stage31")].path
	GameState.replay_mode = true
	GameState.record_sign("stage31")
	_check("replay mode saves no sign", not GameState.has_sign("stage31"))
	var o := await _fly(path, PackedInt32Array(r.thrust), int(r.launch))
	_check("replay mode finds nothing (%s)" % o, o.end != "SIGN" and not GameState.has_sign("stage31"))
	GameState.replay_mode = false
	GameState.record_sign("stage1")
	_check("stage outside the table saves nothing", not GameState.has_sign("stage1"))
	GameState.record_sign("stage31")
	GameState.load_progress()
	_check("sign survives a reload", GameState.has_sign("stage31") and GameState.sign_count() == 1)
	_check("no attempt is counted as clear", not GameState.is_cleared("stage31"))


## 연출 중 키를 누르면 카드가 바로, 한 장만 뜬다.
func _t_sign_card() -> void:
	var r: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://docs/tasks/zodiac-reach.json"))[2]
	var s: Node = load(GameState.STAGES[GameState.stage_index("stage31")].path).instantiate()
	s.input = ThrustInput.replay(PackedInt32Array(r.thrust), int(r.launch))
	add_child(s)
	while not s.finished:
		await get_tree().physics_frame
	var hud: Node = s.get_node("HUD")
	_check("card waits for the reveal", hud._result_panel == null and s.zodiac.is_revealing())
	var k := InputEventKey.new()
	k.keycode = KEY_ENTER
	k.pressed = true
	Input.parse_input_event(k)
	for i in 3:
		await get_tree().process_frame
	var first: Control = hud._result_panel
	_check("a key skips to the card", first != null and not s.zodiac.is_revealing())
	for i in 150:
		await get_tree().physics_frame
	_check("only one card opens", hud._result_panel == first and hud._sign_wait == -1)
	_check("the flight stays stopped", s.finished and s.frame == s.flight_trail.size() + s.launched_at_frame)
	s.free()


## 한 판을 날리고 끝을 돌려준다: end = WIN / 실패 사유 / SIGN / TIME, events = 끝 시그널 수(1이어야 함).
func _fly(path: String, thrust: PackedInt32Array, launch: int) -> Dictionary:
	var s: Node = load(path).instantiate()
	s.input = ThrustInput.replay(thrust, launch)
	var o := {"end": "", "events": 0, "frame": 0}
	var done := func(e: String) -> void:
		o.events += 1
		if o.end == "":
			o.end = e
	s.stage_cleared.connect(func(_a: bool, _b: float) -> void: done.call("WIN"))
	s.stage_failed.connect(func(w: String) -> void: done.call(w))
	s.sign_found.connect(func(_i: int) -> void: done.call("SIGN"))
	add_child(s)
	while o.end == "" and s.frame < launch + 2400:
		await get_tree().physics_frame
	if o.end == "":
		o.end = "TIME"
	for i in 20:
		await get_tree().physics_frame
	o.frame = s.frame
	s.free()
	return o
