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
	for part in ["rescue", "zodiac", "zodiac2", "zodiac3", "sign_rules", "sign_card", "skins", "screens", "pet"]:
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
	_check("a tap right at the find does not skip the reveal", hud._result_panel == null and s.zodiac.is_revealing())
	for i in 30:
		await get_tree().physics_frame
	k = k.duplicate()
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
	# 큰 맵: 카드가 뜨면 전체 보기로 물러나고 둘러볼 수 있다.
	r = JSON.parse_string(FileAccess.get_file_as_string("res://docs/tasks/zodiac-reach.json"))[3]
	s = load(GameState.STAGES[GameState.stage_index("stage40")].path).instantiate()
	s.input = ThrustInput.replay(PackedInt32Array(r.thrust), int(r.launch))
	add_child(s)
	while not s.finished:
		await get_tree().physics_frame
	for i in 180:
		await get_tree().physics_frame
	var cam: Node = s.get_node("StageCamera")
	_check("big map: the player can look around after the card", s.get_node("HUD")._result_panel != null and cam._can_look()
		and is_equal_approx(cam.zoom.x, cam.fit_zoom))
	s.free()


# --- 스킨 --------------------------------------------------------------------

func _stars(n: int) -> void:
	for i in GameState.SLOT_COUNT:
		GameState._cfg.set_value(GameState.sec(GameState.slot_id(i)), "star", i < n)


func _t_skins() -> void:
	for c in [["flame", "blue", 30], ["hull", "shark", 60], ["flame", "violet", 90], ["hull", "manta", 120], ["flame", "white", 150]]:
		_stars(c[2] - 1)
		var before: bool = GameState.is_skin_open(c[0], c[1])
		GameState.set_skin(c[0], c[1])
		var kept: bool = GameState.skin(c[0]) != c[1]
		_stars(c[2])
		_check("%s opens at %d stars, not %d" % [c[1], c[2], c[2] - 1], not before and kept and GameState.is_skin_open(c[0], c[1]))
	GameState.set_skin("hull", "manta")
	_check("chosen hull is worn", GameState.skin("hull") == "manta")
	_stars(10)
	_check("a saved but locked skin falls back to default", GameState.skin("hull") == "")
	_check("need text: next number only", GameState.skin_need_text("flame", "blue").contains("30") and GameState.skin_need_text("hull", "shark").contains("???")
		and not GameState.skin_need_text("hull", "shark").contains("60"))
	_stars(130)
	_check("need text: last tier hides the stage total", GameState.skin_need_text("flame", "white").contains("???"))
	GameState._cfg.set_value(GameState.sec("stage150"), "cleared", true)
	_check("need text: last tier after stage 150", GameState.skin_need_text("flame", "white").contains("150"))
	_stars(0)
	for k in 12:
		_check("aura closed with %d signs" % k, not GameState.is_skin_open("aura", "on"))
		GameState.record_sign(GameState.Zodiac.LIST[k].stage)
	_check("aura open with 12 signs", GameState.is_skin_open("aura", "on"))
	_check("aura is never worn by itself", GameState.skin("aura") == "")
	_check("notice lists the aura", GameState.new_unlocks().size() == 1)
	GameState.mark_unlocks_seen()
	_check("notice comes once", GameState.new_unlocks().is_empty())
	# 펫: 아무 6마리나 구하면 구한 친구가 열리고, 그 뒤로는 구할 때마다 하나씩(사람 2026-12-28). 일부러 순서를 섞는다.
	var pets: Array = GameState.Skins.LIST.pet.slice(1)
	var order := [11, 0, 1, 2, 3, 7, 4, 5, 6, 8, 9, 10]
	for k in 12:
		GameState._cfg.set_value(GameState.sec(GameState.Rescues.LIST[order[k]].stage), "rescued", true)
		var right := true
		for i in 12:
			right = right and GameState.is_skin_open("pet", pets[i].id) == (k >= 5 and order.find(i) <= k)
		_check("%d rescues: only the rescued friends are open, from six on" % (k + 1), right)
		_check("%d rescues: %s" % [k + 1, "a notice" if k >= 5 else "no notice"], GameState.new_unlocks().size() == (1 if k >= 5 else 0))
		if k == 4:
			_check("need text before six", GameState.skin_need_text("pet", "longneck") == tr("UI_NEED_RESCUES"))
		if k == 5:
			_check("need text for a friend not rescued yet", GameState.skin_need_text("pet", "jelly") == tr("UI_NEED_FRIEND") and tr("UI_NEED_FRIEND") != "UI_NEED_FRIEND")
		GameState.mark_unlocks_seen()
	_stars(150)
	for p in [["hull", "manta"], ["flame", "blue"], ["aura", "on"]]:
		GameState.set_skin(p[0], p[1])
	var s: Node = load(GameState.STAGES[0].path).instantiate()
	add_child(s)
	await get_tree().physics_frame
	var hull: Sprite2D = s.ship.get_node("ShipSprite")
	_check("ship wears the choice in a stage", hull.texture.resource_path.contains("manta") and hull.has_node("ShipAura")
		and s.ship.booster_sprite.texture.resource_path.contains("blue"))
	_check("the light keeps the hull's own colours", hull.material == null and hull.self_modulate == Color.WHITE)
	s.free()
	GameState.replay_mode = true
	s = load(GameState.STAGES[0].path).instantiate()
	add_child(s)
	await get_tree().physics_frame
	hull = s.ship.get_node("ShipSprite")
	_check("replay mode shows the default ship", hull.texture.resource_path.ends_with("ship.svg") and not hull.has_node("ShipAura")
		and s.ship.booster_sprite.texture.resource_path.ends_with("flame.svg"))
	s.free()
	GameState.replay_mode = false
	GameState.set_skin("hull", "")
	GameState.set_skin("aura", "")
	_check("back to default", GameState.skin("hull") == "" and GameState.skin("aura") == "")
	for part in ["hull", "flame"]:
		for e in GameState.Skins.LIST[part]:
			_check("preview art = game art: %s" % e.file, FileAccess.get_file_as_string("res://assets/svg/ship/" + e.file) == FileAccess.get_file_as_string("res://assets/svg/ship/big/" + e.file))


func _t_screens() -> void:
	var z: Node = load(GameState.ZODIAC_BOOK_SCENE).instantiate()
	add_child(z)
	z._show_info(0)
	_check("sign of a locked stage hides even the myth", z._p_myth.text == "???" and z._p_name.text == "???" and not z._p_info.visible)
	for i in 9:
		GameState._cfg.set_value(GameState.sec(GameState.slot_id(i)), "cleared", true)
	z._show_info(0)
	_check("open stage: myth only, no name or number", z._p_myth.text != "???" and z._p_name.text == "???" and not z._p_info.visible)
	GameState.record_sign("stage9")
	z._show_info(0)
	_check("found: name and stage number", z._p_name.text == tr("SIGN_CANCER") and z._p_info.text.contains("9"))
	z.free()
	var d: Node = load(GameState.SHIP_DRESS_SCENE).instantiate()
	add_child(d)
	d._turn(0, 1)
	_check("dress: locked hull is shown as a shade and not saved", d._hull.material != null and GameState.skin("hull") == "" and d._values.hull.text.contains("???"))
	_stars(60)
	d._turn(0, 1)
	d._turn(0, -1)
	_check("dress: open hull is worn at once", d._hull.material == null and GameState.skin("hull") == "shark")
	d._reset()
	_check("dress: reset", GameState.skin("hull") == "" and d._at.hull == 0)
	d.free()


# --- 펫 ----------------------------------------------------------------------

func _pet_stage(n: int, id := "jelly") -> Node:
	GameState._cfg.set_value(GameState.sec("stage" + str(n)), "attempts", 0)
	var s: Node = load(GameState.STAGES[n - 1].path).instantiate()
	s.input = ThrustInput.replay(PackedInt32Array(), 1 << 28)
	add_child(s)
	s.set_pet(id)
	return s


func _pet_reset(s: Node, attempt: int) -> void:
	GameState._cfg.set_value(GameState.sec(s.stage_id), "attempts", attempt)
	s._pet_done = false
	s._pet_rolled = {}
	s._pet_shield = false
	s._heat_guard_until = -1
	s.shield_state = 0
	s.finished = false
	s.launched = true


## kind가 성공(want)하는 첫 시도 번호.
func _attempt(s: Node, kind: String, want: bool, other := "", other_want := false) -> int:
	for a in 2000:
		_pet_reset(s, a)
		if s.pet_roll(kind) == want:
			if other == "":
				return a
			s._pet_done = false
			if s.pet_roll(other) == other_want:
				return a
	return -1


func _t_pet() -> void:
	var s := _pet_stage(31)
	s.ship.rotation = 0.3
	s.ship.lens_turn = 0.9
	var back: Vector2 = s.pet._goal() - s.ship.global_position
	s.ship.lens_turn = 0.0
	_check("pet follows the drawn heading inside a lens ring", absf(angle_difference(back.angle(), (s.pet._goal() - s.ship.global_position).angle() + 0.9)) < 0.01)
	# 확률: 앞 여섯은 같은 낮은 값, 뒤 여섯은 도감 순서대로 커진다.
	var pets: Array = GameState.Skins.LIST.pet.slice(1)
	for kind in ["fuel", "shield"]:
		var row: Array = pets.map(func(e): return GameState.Skins.pet_chance(e.id, kind))
		var rising := true
		for i in range(1, 12):
			rising = rising and (row[i] == row[0] if i < 6 else row[i] > row[i - 1])
		_check("%s: first six share the low chance, then it rises %s" % [kind, row], rising)
	for c in [["fuel", "jelly"], ["shield", "jelly"], ["fuel", "crystal"], ["shield", "longneck"], ["fuel", "longneck"]]:
		var kind: String = c[0]
		s.set_pet(c[1])
		var want: float = GameState.Skins.pet_chance(c[1], kind)
		var hits := 0
		var same := true
		for a in 4000:
			_pet_reset(s, a)
			var r: bool = s.pet_roll(kind)
			_pet_reset(s, a)
			same = same and s.pet_roll(kind) == r
			hits += 1 if r else 0
		_check("%s %s chance is about %.2f (%.3f)" % [c[1], kind, want, hits / 4000.0], absf(hits / 4000.0 - want) < 0.025)
		_check("%s: same attempt, same result" % kind, same)
	s.set_pet("jelly")
	var both := 0
	for a in 500:
		_pet_reset(s, a)
		both += 1 if s.pet_roll("fuel") and (s.pet_roll("shield") or s.pet_roll("fuel")) else 0
	_check("one success a run in total", both == 0)
	var ok_a := _attempt(s, "shield", true)
	# 빙결탄은 막지 않는다(얼어야 풀리는 스테이지가 있음, 사람 2026-12-28).
	_pet_reset(s, ok_a)
	var ice := Node2D.new()
	ice.set_script(preload("res://scenes/tests/IceShot.gd"))
	s.add_child(ice)
	s._apply_shells(s.ship.global_position)
	_check("a freeze shot still freezes with a pet", s.freeze_until == s.frame + 30 and s.freeze_hits == 1 and s.shield_state == 0 and s._pet_rolled.is_empty())
	ice.free()
	s.freeze_until = -1
	for reason in ["LASER", "STORM", "SGR", "COMET", "HAZARD", "MOON_COLLISION"]:
		_pet_reset(s, ok_a)
		s.game_over(reason)
		_check("pet blocks %s" % reason, not s.finished and s.shield_state == s.Shield.BROKEN and s.ship.shield_color == s.pet.color)
	s.game_over("PLANET_COLLISION")
	_check("the pet's shield does not save from a planet", s.finished)
	for reason in ["PLANET_COLLISION", "PULSAR_COLLISION", "CORONA", "JET", "DISK", "FLARE", "BLACK_HOLE", "COLLAPSE", "MAP_OUT"]:
		_pet_reset(s, ok_a)
		s.game_over(reason)
		_check("pet does not block %s" % reason, s.finished and s._pet_rolled.is_empty())
	var no_a := _attempt(s, "shield", false)
	_pet_reset(s, no_a)
	s.game_over("LASER")
	_check("a failed roll fails the run", s.finished)
	_pet_reset(s, ok_a)
	s.shield_state = s.Shield.READY
	s.game_over("LASER")
	_check("item shield goes first", not s.finished and s._pet_rolled.is_empty() and s.shield_state == s.Shield.BROKEN)
	_pet_reset(s, no_a)
	s.set_pet("")
	_check("no pet, no help", not s.pet_roll("fuel") and s.pet == null)
	s.free()
	# 과열(화염 행성·붉은 요정은 같은 열 게이지): 약 0.5초 버텨 준다. 그 안에 나가면 살고, 머물면 터진다.
	s = _pet_stage(31)
	var hot := Node2D.new()
	hot.set_script(preload("res://scenes/tests/HotZone.gd"))
	s.add_child(hot)
	s._heat_on = true
	for leave in [true, false]:
		_pet_reset(s, ok_a if s.stage_id == "stage31" else 0)
		s.heat = 0.999
		hot.inside = true
		var held := 0
		for i in 60:
			s.frame += 1
			if leave and i == 20:
				hot.inside = false
			s._apply_abilities()
			if s.finished:
				break
			held += 1
		if leave:
			_check("pet holds back the heat, leaving in time survives", not s.finished and s.heat < 1.0 and s.shield_state == s.Shield.BROKEN)
		else:
			_check("staying in the heat still explodes after about 0.5 s (%d frames)" % held, s.finished and held >= 28 and held <= 34)
	_pet_reset(s, no_a)
	s._heat_guard_until = -1
	s.heat = 0.999
	s._apply_abilities()
	_check("heat without the pet's luck explodes at once", s.finished)
	s.free()
	# 실제 비행: 연료를 다 쓰면 15%가 한 번 찬다.
	s = _pet_stage(1)
	var fa := _attempt(s, "fuel", true)
	s.free()
	for want in [fa, -1]:
		s = _pet_stage(1)
		if want < 0:
			want = _attempt(s, "fuel", false)
		s.free()
		GameState._cfg.set_value(GameState.sec("stage1"), "attempts", want - 1)  # 출발하며 하나 는다
		s = load(GameState.STAGES[0].path).instantiate()
		s.input = ThrustInput.replay(PackedInt32Array([0, 100000]), 0)
		s.fuel_seconds = 0.2
		add_child(s)
		s.set_pet("jelly")
		var peak := 0.0
		var spent := 0.0
		while not s.finished and s.frame < 200:
			await get_tree().physics_frame
			spent = maxf(spent, s.flight_burn.count(1) / 60.0)
			if s.pet_fueled:
				peak = maxf(peak, s.ship.fuel_ratio())
		if want == fa:
			_check("fuel gift is 15%% of the tank, once (peak %.3f, burned %.2f s)" % [peak, spent], s.pet_fueled and peak <= 0.1501 and peak > 0.05 and spent <= 0.2 * 1.15 + 0.04)
		else:
			_check("no gift when the roll fails", not s.pet_fueled and spent <= 0.22)
		s.free()
	# 리플레이에는 없다.
	for k in 12:
		GameState._cfg.set_value(GameState.sec(GameState.Rescues.LIST[k].stage), "rescued", true)
	GameState.set_skin("pet", "jelly")
	s = load(GameState.STAGES[0].path).instantiate()
	add_child(s)
	_check("a normal run has the chosen pet", s.pet_id == "jelly" and s.pet != null)
	_check("no aura on the pet without the light", s.pet._art.get_node_or_null("ShipAura") == null)
	s.free()
	# 성좌의 빛은 펫도 감싼다. 펫 그림 색은 그대로.
	for z in GameState.Zodiac.LIST:
		GameState.record_sign(z.stage)
	GameState.set_skin("aura", "on")
	s = load(GameState.STAGES[0].path).instantiate()
	add_child(s)
	_check("the light wraps the pet too and keeps its colours", s.pet._art.get_node_or_null("ShipAura") != null
		and s.pet._art.material == null and s.pet._art.self_modulate == Color.WHITE)
	s.free()
	s = load(GameState.STAGES[0].path).instantiate()
	s.input = ThrustInput.replay(PackedInt32Array(), 0)
	add_child(s)
	_check("replayed input has no pet", s.pet == null)
	s.free()
	GameState.replay_mode = true
	s = load(GameState.STAGES[0].path).instantiate()
	add_child(s)
	_check("replay mode has no pet", s.pet == null)
	s.free()
	GameState.replay_mode = false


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
