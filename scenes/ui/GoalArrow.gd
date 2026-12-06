class_name GoalArrow
extends Node2D

## 큰 맵(T48): Goal이 화면 밖이면 화면 가장자리에 Goal 쪽을 가리키는 화살표를 그린다.
## StageBase가 큰 맵일 때만 화면 고정 CanvasLayer 안에 만든다. 보이기 전용(시뮬 무관).

const MARGIN := 40.0
const SIZE := 24.0
## 이만큼 화면 안쪽까지 들어와야 "보인다"로 친다(Goal 링 반경 근처).
const INSIDE_PAD := 20.0

var goal: Node2D
## 지금 화살표를 그리는가(FlowRunner 검사용).
var showing := false
var _tip := Vector2.ZERO
var _dir := Vector2.RIGHT


func _process(_delta: float) -> void:
	# 위치는 바꾸지 않고 그림만 다시 그린다(카메라 위치를 읽기만 한다).
	_update()
	queue_redraw()


func _update() -> void:
	showing = false
	if goal == null or not is_instance_valid(goal):
		return
	var vp := get_viewport_rect().size
	var p := get_viewport().get_canvas_transform() * goal.global_position
	if Rect2(Vector2.ZERO, vp).grow(-INSIDE_PAD).has_point(p):
		return
	var c := vp * 0.5
	var d := p - c
	if d.length_squared() < 1.0:
		return
	# 가운데에서 Goal 쪽 반직선이 (가장자리 - MARGIN) 사각형과 만나는 점.
	var half := c - Vector2(MARGIN, MARGIN)
	var s := minf(half.x / maxf(absf(d.x), 0.001), half.y / maxf(absf(d.y), 0.001))
	_tip = c + d * s
	_dir = d.normalized()
	showing = true


func _draw() -> void:
	if not showing:
		return
	var n := _dir.orthogonal()
	var base := _tip - _dir * SIZE
	var pts := PackedVector2Array([_tip, base + n * SIZE * 0.62, base - n * SIZE * 0.62])
	var glow := PackedVector2Array([_tip + _dir * 5.0, base - _dir * 3.0 + n * (SIZE * 0.62 + 6.0), base - _dir * 3.0 - n * (SIZE * 0.62 + 6.0)])
	draw_colored_polygon(glow, Color(UiKit.C_GOAL, 0.22))
	draw_colored_polygon(pts, UiKit.C_GOAL)
	pts.append(_tip)
	draw_polyline(pts, UiKit.C_INK, 2.0, true)
	# 화살표 뒤 작은 Goal 고리(Goal 그림과 같은 색): 마우스 커서와 구별되게.
	var ring := base - _dir * 11.0
	draw_circle(ring, 9.0, Color(UiKit.C_INK, 0.75))
	draw_arc(ring, 9.0, 0.0, TAU, 24, UiKit.C_GOAL, 2.5, true)
	draw_circle(ring, 3.0, UiKit.C_GOAL)
