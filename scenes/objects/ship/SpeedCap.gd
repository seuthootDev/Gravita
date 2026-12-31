extends Node2D

## 최고 속도 표시(2026-12-31 사람 결정, 보이기만). 우주선 자식이지만 top_level = 월드 좌표로 그린다.
## max_speed에 닿아 있는 동안 우주선 위에 "MAX", 그때 추진하면(wasted) 불꽃 대신 회색 연기
## = 연료가 속력이 되지 않는다. 물리 프레임마다 step() 한 번(결정적, 시뮬 무관).

const C_CAP := Color("#C9C6FF")
const C_WASTE := Color("#FFB98A")
const C_SMOKE := Color("#A8A9B8")
const TEXT := "MAX"  ## 13개 언어가 같이 쓰는 기호(번역하지 않음)
const LIFT := 30.0  ## 우주선에서 글자 아랫줄까지(화면 px)
const TAIL := 24.0  ## 꼬리 끝(월드 px)
const PUFF_LIFE := 32

var level := 0.0  ## 글자 진하기 0~1
var wasted := false
var _at := Vector2.ZERO
var _tick := 0
var _puffs: Array[Dictionary] = []  ## {p, v, age, r}


func _init() -> void:
	top_level = true


## at·vel = 우주선 자리와 속도(월드).
func step(l: float, w: bool, at: Vector2, vel: Vector2) -> void:
	level = l
	wasted = w
	_at = at
	for q in _puffs:
		q.p += q.v
		q.v *= 0.9
		q.age += 1
	while not _puffs.is_empty() and _puffs[0].age >= PUFF_LIFE:
		_puffs.pop_front()
	if w:
		var dir := vel.normalized()
		var side := sin(_tick * 2.4)
		_puffs.append({"p": at - dir * (TAIL + 3.0 * sin(_tick * 1.9)) + dir.orthogonal() * side * 2.0, "v": vel / 60.0 * 0.6 + dir.orthogonal() * side * 0.55, "age": 0, "r": 4.6 + 1.4 * sin(_tick * 1.3)})
		_tick += 1
	else:
		_tick = 0
	visible = level > 0.0 or not _puffs.is_empty()
	if visible:
		queue_redraw()


func clear() -> void:
	level = 0.0
	wasted = false
	_puffs.clear()
	visible = false


func _draw() -> void:
	for q in _puffs:
		var t: float = float(q.age) / PUFF_LIFE
		var r: float = q.r * (1.0 + 1.8 * t)
		var a := 0.13 * (1.0 - t)
		for m: float in [1.0, 0.72, 0.44]:  # 겹친 원 셋 = 가장자리가 흐린 뭉치
			draw_circle(q.p, r * m, Color(C_SMOKE, a), true, -1.0, true)
	if level <= 0.0:
		return
	# 줌과 상관없이 화면에서 같은 크기로 읽히게 한다.
	var k := 1.0 / maxf(0.05, get_canvas_transform().get_scale().x)
	var f := UiKit.hand_font("latin")
	var px := UiKit.hand_size(15, "latin")
	var w := f.get_string_size(TEXT, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
	draw_set_transform(_at + Vector2(0.0, -LIFT * maxf(k, 1.0)), 0.0, Vector2(k, k))
	draw_string_outline(f, Vector2(-w * 0.5, 0.0), TEXT, HORIZONTAL_ALIGNMENT_LEFT, -1, px, 6, Color(0.0, 0.0, 0.02, 0.75 * level))
	draw_string(f, Vector2(-w * 0.5, 0.0), TEXT, HORIZONTAL_ALIGNMENT_LEFT, -1, px, Color(C_WASTE if wasted else C_CAP, level))
