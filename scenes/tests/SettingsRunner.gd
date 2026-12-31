extends Node

## 설정 화면 시험(언어·음량·키). 저장 파일을 지우므로 APPDATA를 따로 둔다.
## 실행: godot --headless --fixed-fps 60 --path . res://scenes/tests/SettingsRunner.tscn → 마지막 줄 [SET] DONE ok=<bool>.

var _ok := true


func _ready() -> void:
	get_tree().current_scene = null
	GameState.dev_unlock_all = true
	await get_tree().process_frame
	GameState.reset_progress()
	GameState.set_locale(GameState.locale())
	Keys.load_prefs()
	_check("first run is English", GameState.locale() == "en" and TranslationServer.get_locale() == "en")

	GameState.goto_menu()
	var menu := await _scene("StartScreen")
	var btn: Button = null
	for b in menu.find_children("*", "Button", true, false):
		if b.text == tr("UI_SETTINGS"):
			btn = b
	_check("menu has Settings", btn != null)
	# 고르는 소리: 게임이 스스로 고르면 조용히, 사람이 옮기면 들린다.
	_check("sound: opening the menu is silent", menu.start_button.has_focus() and _move_sound() < 0)
	for i in 20:
		await get_tree().process_frame
	await _tap(KEY_DOWN)
	_check("sound: moving in the menu is heard", _move_sound() > 0)
	GameState.goto_stage_select()
	var sel := await _scene("StageSelect")
	for i in 20:
		await get_tree().process_frame
	Audio._last_f.clear()
	await _tap(KEY_E)
	var p1: int = sel.page
	sel._next_btn.pressed.emit()
	await get_tree().process_frame
	sel.set_page(5)
	_check("sound: changing the unit is silent", p1 > 0 and sel.page == 5 and _move_sound() < 0)
	sel.set_page(5, 30)
	for i in 5:
		await get_tree().process_frame
	await _tap(KEY_RIGHT)
	_check("sound: moving between stages is heard", _move_sound() > 0)
	GameState.goto_menu()
	menu = await _scene("StartScreen")
	for b in menu.find_children("*", "Button", true, false):
		if b.text == tr("UI_SETTINGS"):
			btn = b
	btn.pressed.emit()
	var s := await _scene("Settings")
	_check("settings opens on the current language", s._lang_btns["en"].has_focus() and s._lang_btns.size() == 13)

	# 언어: 13개 모두 바로 바뀌고 저장된다. 이름은 그 언어로.
	for l in GameState.LOCALES:
		s._lang_btns[l].pressed.emit()
		for i in 3:
			await get_tree().process_frame
		_check("language %s: applied, saved, still focused" % l, TranslationServer.get_locale() == l
			and _saved("locale", "en") == l and s._lang_btns[l].has_focus() and s._lang_btns[l].text == tr("LANG_NAME"))
	s._lang_btns["ko"].pressed.emit()
	for i in 3:
		await get_tree().process_frame
	_check("all text follows the language", _labels(s).has("키보드") and _labels(s).has("설정"))

	# 음량: ←로 5%, 버스에 반영, 0이면 안 들림.
	var bar: VolumeBar = s._bars["Music"]
	_check("volume: music starts at 70%, others at 100%", is_equal_approx(bar.value, 0.7) and is_equal_approx(s._bars["SFX"].value, 1.0) and is_equal_approx(s._bars["Master"].value, 1.0))
	bar.grab_focus()
	await _tap(KEY_LEFT)
	_check("volume: left = 65%% (%s)" % bar.value, is_equal_approx(bar.value, 0.65) and is_equal_approx(_saved("vol_Music", 1.0), 0.65)
		and AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")) < -0.5)
	Audio.set_volume("Music", 0.0)
	_check("volume: 0 = silent", AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")) <= -80.0)
	Audio.set_volume("Music", 1.0)
	_check("volume: 100% = tuned level", is_zero_approx(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music"))))

	# 키: 새 키, 못 쓰는 키, 취소, 맞바꿈, 되돌리기.
	s._key_btns["thrust"].pressed.emit()
	await _tap(KEY_5)
	_check("key: a number is refused, still waiting", Keys.code("thrust") == KEY_SPACE and s._listen == "thrust")
	await _tap(KEY_ESCAPE)
	_check("key: Esc cancels and stays on the screen", s._listen == "" and get_tree().current_scene == s and Keys.code("thrust") == KEY_SPACE)
	s._key_btns["thrust"].pressed.emit()
	await _tap(KEY_X)
	_check("key: thrust = X", Keys.code("thrust") == KEY_X and s._key_labels["thrust"].text == "X")
	s._key_btns["launch"].pressed.emit()
	await _tap(KEY_R)
	_check("key: taken key is swapped", Keys.code("launch") == KEY_R and Keys.code("restart") == KEY_ENTER
		and s._key_labels["restart"].text == "Enter")
	Keys.load_prefs()
	_check("key: saved", Keys.code("thrust") == KEY_X and Keys.code("launch") == KEY_R and Keys.code("restart") == KEY_ENTER)

	# 게임에서: 바꾼 키만 듣는다.
	GameState.goto_stage("stage1")
	var st := await _scene("Stage1")
	_check("hud shows the new keys", _labels(st).any(func(t: String) -> bool: return t.begins_with("R 출발") and t.contains("X")))
	_hold(KEY_SPACE, true)
	for i in 2:  # 넣은 키는 다음 프레임에 반영된다
		await get_tree().process_frame
	await get_tree().physics_frame
	_check("game: Space no longer thrusts", not st.input.is_thrusting(st.frame))
	_hold(KEY_SPACE, false)
	_hold(KEY_X, true)
	for i in 2:  # 넣은 키는 다음 프레임에 반영된다
		await get_tree().process_frame
	await get_tree().physics_frame
	_check("game: X thrusts", st.input.is_thrusting(st.frame))
	_hold(KEY_X, false)
	await _tap(KEY_R)
	await get_tree().physics_frame
	_check("game: R launches", st.launched)
	var id := st.get_instance_id()
	await _tap(KEY_ENTER)
	for i in 10:
		await get_tree().process_frame
	_check("game: Enter restarts", not is_instance_id_valid(id) and not get_tree().current_scene.launched)

	await _pause_menu()

	Keys.reset()
	_check("keys: default", Keys.DEFAULTS.keys().all(func(a: String) -> bool: return Keys.code(a) == Keys.DEFAULTS[a]) and Keys.pan_text() == "←→↑↓")
	GameState.set_pref("keys", {"thrust": KEY_R, "launch": KEY_ESCAPE, "nope": 3, "map": "x"})
	Keys.load_prefs()
	_check("keys: a broken save falls back to the defaults", Keys.code("thrust") == KEY_SPACE and Keys.code("launch") == KEY_ENTER)
	GameState.set_pref("locale", "xx")
	_check("language: unknown value = English", GameState.locale() == "en")
	GameState.reset_progress()
	print("[SET] DONE ok=%s" % _ok)
	get_tree().quit(0 if _ok else 1)


## 스테이지 안 메뉴: 비행 중 Esc = 그 프레임에 멈춤, 설정에서 바꾼 소리·키가 그 자리에서 듣고, 이어 하면 다음 프레임부터.
func _pause_menu() -> void:
	Keys.reset()
	GameState.goto_stage("stage3")
	var st := await _scene("Stage3")
	await _tap(KEY_ENTER)
	for i in 10:
		await get_tree().physics_frame
	await _tap(KEY_ESCAPE)
	var m: PauseMenu = st.get_node_or_null("PauseMenu")
	var f: int = st.frame
	var pos: Vector2 = st.ship.global_position
	for i in 30:
		await get_tree().physics_frame
	_check("pause: Esc in flight freezes the frame", m != null and get_tree().paused and st.launched and f > 0 and st.frame == f and st.ship.global_position == pos)
	for i in 4:
		await _tap(KEY_DOWN)
	var own := get_viewport().gui_get_focus_owner() as Button
	_check("pause: arrows stay inside the menu", own != null and own.text == tr("UI_CONTINUE"))
	await _tap(KEY_R)
	_check("pause: stage keys do nothing", get_tree().current_scene == st and st.get_node_or_null("PauseMenu") == m)
	await _tap(KEY_DOWN)
	await _tap(KEY_DOWN)
	await _tap(KEY_ENTER)
	var s: Control = m._settings
	_check("pause: settings open over the stage, no language", s != null and s._lang_btns.is_empty() and s._bars["Master"].has_focus() and not st.get_node("HUD").visible)
	await _tap(KEY_LEFT)
	_check("pause: volume changes", is_equal_approx(Audio.volume("Master"), 0.95))
	await _tap(KEY_F11)
	_check("F11: on, saved, row follows", _saved("fullscreen", false) == true and s._full_value.text == tr("UI_ON"))
	s._full_value.get_parent().pressed.emit()
	_check("fullscreen row: off", _saved("fullscreen", true) == false and s._full_value.text == tr("UI_OFF"))
	s._key_btns["restart"].pressed.emit()
	await _tap(KEY_T)
	s._key_btns["restart"].pressed.emit()
	await _tap(KEY_ESCAPE)
	_check("pause: Esc while waiting for a key only cancels", m._settings == s and Keys.code("restart") == KEY_T)
	await _tap(KEY_ESCAPE)
	await get_tree().process_frame
	_check("pause: Esc goes back to the menu, still frozen", m._settings == null and m._box.visible and get_tree().paused and st.frame == f)
	_check("pause: hud shows the new key", st.find_children("*", "Button", true, false).any(func(b: Button) -> bool: return b.text == "T " + tr("UI_RESTART_BIG")))
	await _tap(KEY_ESCAPE)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_check("pause: resumes from the same frame", not get_tree().paused and st.frame > f and st.frame <= f + 5 and st.ship.global_position.distance_to(pos) < 60.0)
	_check("pause: menu is gone", not is_instance_valid(m) and st.get_node("HUD").visible)
	await _tap(KEY_ESCAPE)
	var id := st.get_instance_id()
	_menu_button(st, "UI_RESTART_BIG").pressed.emit()
	for i in 10:
		await get_tree().process_frame
	_check("pause: restart unfreezes", not is_instance_id_valid(id) and not get_tree().paused)
	# 준비 단계: Enter로 "이어하기"를 골라도 출발하지 않는다.
	st = await _scene("Stage3")
	await _tap(KEY_ESCAPE)
	await _tap(KEY_ENTER)
	for i in 3:
		await get_tree().physics_frame
	_check("pause: Enter on Continue does not launch", not get_tree().paused and not st.launched)
	await _tap(KEY_ESCAPE)
	_menu_button(st, "UI_STAGE_SELECT").pressed.emit()
	await _scene("StageSelect")
	_check("pause: stage select unfreezes", not get_tree().paused)
	Audio.set_volume("Master", 1.0)


func _menu_button(st: Node, key: String) -> Button:
	for b in st.get_node("PauseMenu").find_children("*", "Button", true, false):
		if b.text == tr(key):
			return b
	return null



func _check(what: String, ok: bool) -> void:
	_ok = _ok and ok
	print("[SET] %s %s" % ["PASS" if ok else "FAIL", what])


func _move_sound() -> int:
	return Audio._last_f.get(Audio.SFX["ui_move"], -1)


func _saved(key: String, default: Variant) -> Variant:
	var c := ConfigFile.new()
	c.load(GameState.SAVE_PATH)
	return c.get_value(GameState.PREFS_SECTION, key, default)


func _scene(n: String) -> Node:
	for i in 300:
		await get_tree().process_frame
		var s := get_tree().current_scene
		if s and s.name == n and s.is_node_ready():
			return s
	push_error("scene %s did not open" % n)
	return null


func _labels(n: Node) -> Array:
	return n.find_children("*", "Label", true, false).map(func(l: Label) -> String: return l.text)


func _hold(k: Key, on: bool) -> void:
	var e := InputEventKey.new()
	e.keycode = k
	e.pressed = on
	Input.parse_input_event(e)


func _tap(k: Key) -> void:
	_hold(k, true)
	await get_tree().process_frame
	_hold(k, false)
	await get_tree().process_frame
