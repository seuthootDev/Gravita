class_name Keys
extends RefCounted

## 사용자가 바꿀 수 있는 키(설정 화면, 사람 2026-12-28). 동작 → 키 하나, 저장 = GameState pref "keys"(처음과 다른 것만).
## 바꿀 수 없는 키: Esc(뒤로)·F11(전체 화면)·숫자(아이템)·Tab·Backspace·Delete·조합 키. 메뉴 화면의 방향키·Enter도 그대로.

const DEFAULTS := {
	"thrust": KEY_SPACE, "launch": KEY_ENTER, "restart": KEY_R, "items": KEY_H, "map": KEY_F, "result": KEY_V,
	"pan_left": KEY_LEFT, "pan_right": KEY_RIGHT, "pan_up": KEY_UP, "pan_down": KEY_DOWN,
}
## 설정 화면에 보일 이름(번역 키).
const LABELS := {
	"thrust": "UI_THRUST", "launch": "UI_LAUNCH", "restart": "UI_RESTART_BIG", "items": "UI_ITEMS", "map": "UI_WHOLE_MAP",
	"result": "UI_SHOW_RESULT", "pan_left": "UI_PAN_LEFT", "pan_right": "UI_PAN_RIGHT", "pan_up": "UI_PAN_UP", "pan_down": "UI_PAN_DOWN",
}
const RESERVED: Array[int] = [KEY_NONE, KEY_UNKNOWN, KEY_ESCAPE, KEY_TAB, KEY_BACKTAB, KEY_BACKSPACE, KEY_DELETE,
	KEY_SHIFT, KEY_CTRL, KEY_ALT, KEY_META, KEY_CAPSLOCK, KEY_NUMLOCK, KEY_SCROLLLOCK, KEY_PRINT, KEY_MENU, KEY_F11]
const ARROWS := {KEY_LEFT: "←", KEY_RIGHT: "→", KEY_UP: "↑", KEY_DOWN: "↓"}
const PREF := "keys"

static var _map := DEFAULTS.duplicate()


static func load_prefs() -> void:
	_map = DEFAULTS.duplicate()
	var saved: Variant = GameState.get_pref(PREF, {})
	if not saved is Dictionary:
		return
	var next := _map.duplicate()
	for a in saved:
		if DEFAULTS.has(a) and saved[a] is int and allowed(saved[a]):
			next[a] = saved[a]
	# 저장 파일을 손댔을 때: 두 동작이 한 키를 쓰면 처음 키로.
	var used := {}
	for a in next:
		if used.has(next[a]):
			return
		used[next[a]] = true
	_map = next


static func code(action: String) -> int:
	return _map[action]


static func allowed(k: int) -> bool:
	return not (k in RESERVED) and not (k >= KEY_0 and k <= KEY_9) and not (k >= KEY_KP_0 and k <= KEY_KP_9)


## 이 키 이벤트가 그 동작인가(출발이 Enter면 숫자판 Enter도).
static func hit(e: InputEventKey, action: String) -> bool:
	var c := code(action)
	return e.keycode == c or (c == KEY_ENTER and e.keycode == KEY_KP_ENTER)


## 지금 누르고 있는가.
static func down(action: String) -> bool:
	return Input.is_key_pressed(code(action) as Key)


## 키를 바꾸고 저장한다. 다른 동작이 쓰던 키면 서로 맞바꾼다. 쓸 수 없는 키면 false.
static func assign(action: String, k: int) -> bool:
	if k == KEY_KP_ENTER:
		k = KEY_ENTER
	if not allowed(k):
		return false
	for a in _map:
		if a != action and _map[a] == k:
			_map[a] = _map[action]
	_map[action] = k
	_save()
	return true


static func reset() -> void:
	_map = DEFAULTS.duplicate()
	_save()


static func _save() -> void:
	var diff := {}
	for a in _map:
		if _map[a] != DEFAULTS[a]:
			diff[a] = _map[a]
	GameState.set_pref(PREF, diff)


static func text(action: String) -> String:
	var c := code(action)
	return ARROWS.get(c, OS.get_keycode_string(c as Key))


## 화면 이동 키 넷을 한 덩어리로("←→↑↓", 바꿨으면 "A/D/W/S").
static func pan_text() -> String:
	var t: Array[String] = [text("pan_left"), text("pan_right"), text("pan_up"), text("pan_down")]
	return ("" if t.all(func(s: String) -> bool: return s in ARROWS.values()) else "/").join(t)
