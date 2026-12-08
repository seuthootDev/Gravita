class_name LaunchButton
extends Button

## 출발 버튼(사람 2026-12-08 "좀 세련되게"): 알약 모양 유리 판 + 왼쪽 페리윙클 원(위 화살표) + "출발" + ENTER 키캡.
## 대기 중에는 원 둘레 고리가 천천히 퍼지며 사라지고(맥동), 올리면 판이 페리윙클로 옅게 차오른다.
## 포커스를 받지 않는다(Space가 버튼을 눌러 출발해 버림) — 키는 StageBase가 Enter로 받는다.

const W := 172.0
const H := 48.0

var _t := 0.0
var _hover_k := 0.0


func _init() -> void:
	text = ""
	focus_mode = Control.FOCUS_NONE
	custom_minimum_size = Vector2(W, H)
	tooltip_text = "Enter"
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var e := StyleBoxEmpty.new()
	for k in ["normal", "hover", "pressed", "focus", "disabled"]:
		add_theme_stylebox_override(k, e)


func _process(delta: float) -> void:
	_t += delta
	_hover_k = move_toward(_hover_k, 1.0 if is_hovered() else 0.0, delta * 6.0)
	queue_redraw()


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, size)
	var rad := size.y * 0.5
	var press := 1.0 if button_pressed or (is_hovered() and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)) else 0.0

	# 판: 어두운 유리 → 올리면 페리윙클이 옅게 찬다.
	var bg := StyleBoxFlat.new()
	bg.bg_color = Color(UiKit.C_BG, 0.88).lerp(Color(0.20, 0.22, 0.36, 0.95), _hover_k * 0.8 + press * 0.2)
	bg.set_corner_radius_all(int(rad))
	bg.border_color = Color(UiKit.C_PERI, 0.45 + 0.55 * _hover_k)
	bg.set_border_width_all(1)
	bg.anti_aliasing = true
	bg.shadow_color = Color(UiKit.C_PERI, 0.10 + 0.14 * _hover_k)
	bg.shadow_size = 10
	draw_style_box(bg, r)

	# 왼쪽 원 + 맥동 고리.
	var c := Vector2(rad, rad)
	var cr := rad - 9.0
	var ph := fmod(_t / 1.8, 1.0)
	draw_arc(c, cr + 2.0 + ph * 9.0, 0, TAU, 48, Color(UiKit.C_PERI, 0.45 * (1.0 - ph)), 1.0, true)
	draw_circle(c, cr, UiKit.C_PERI)
	# 위 화살표(로켓 기수): 꽉 찬 삼각형 + 짧은 꼬리.
	var lift := -1.5 * _hover_k + press
	var tip := c + Vector2(0, -7 + lift)
	draw_colored_polygon(PackedVector2Array([tip, c + Vector2(6, 4 + lift), c + Vector2(0, 1.5 + lift), c + Vector2(-6, 4 + lift)]), UiKit.C_BG)

	# 글자.
	var f := UiKit.sans()
	var tx := rad * 2.0 + 4.0
	draw_string(f, Vector2(tx, size.y * 0.5 + 6), "출발", HORIZONTAL_ALIGNMENT_LEFT, -1, 17, UiKit.C_TEXT)

	# ENTER 키캡.
	var m := UiKit.mono()
	var kw := 46.0
	var kr := Rect2(size.x - kw - 14.0, size.y * 0.5 - 10.0, kw, 20.0)
	var kb := StyleBoxFlat.new()
	kb.bg_color = Color(1, 1, 1, 0.04)
	kb.border_color = Color(1, 1, 1, 0.18 + 0.2 * _hover_k)
	kb.set_border_width_all(1)
	kb.border_width_bottom = 2
	kb.set_corner_radius_all(4)
	draw_style_box(kb, kr)
	draw_string(m, Vector2(kr.position.x, kr.position.y + 14), "ENTER", HORIZONTAL_ALIGNMENT_CENTER, kw, 9, Color(UiKit.C_MUTED, 0.9 + 0.1 * _hover_k))
