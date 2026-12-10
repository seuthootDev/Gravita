class_name GoalArrow
extends Node2D

## Goal 화살표. StageBase가 모든 스테이지에 화면 고정 CanvasLayer(HUD 아래) 안에 만든다. 보이기 전용(시뮬 무관).
## - 큰 맵(T48): Goal이 화면 밖이면 화면 가장자리에 Goal 쪽 화살표.
## - 가림(T96f): Goal이 화면 안인데 HUD 컨트롤(`HUD.goal_cover_rects()`)에 가려지면, 그 사각형 바깥 가장 가까운 변에서
##   Goal 쪽을 가리킨다. 준비 묶음(아이템 바·출발 패널)은 출발하면 사라지므로 그 가림 화살표도 꺼진다.

const MARGIN := 40.0
const SIZE := 24.0
## 이만큼 화면 안쪽까지 들어와야 "보인다"로 친다(Goal 링 반경 근처).
const INSIDE_PAD := 20.0
## 가림 판정: Goal 중심이 사각형을 이만큼 넓힌 안이면 가려졌다고 본다(링 가장자리만 걸쳐도 중심이 덮이면 안 보인다).
const COVER_PAD := 8.0
## 가림 화살표 촉과 가림 사각형 변 사이 간격.
const COVER_GAP := 6.0

var goal: Node2D
## 지금 화살표를 그리는가(FlowRunner 검사용).
var showing := false
## 지금 화살표가 "가림" 화살표인가(T96f, FlowRunner 검사용).
var covered := false
var _tip := Vector2.ZERO
var _dir := Vector2.RIGHT


func _process(_delta: float) -> void:
	# 위치는 바꾸지 않고 그림만 다시 그린다(카메라 위치·HUD 사각형을 읽기만 한다).
	_update()
	queue_redraw()


func _update() -> void:
	showing = false
	covered = false
	if goal == null or not is_instance_valid(goal):
		return
	var vp := get_viewport_rect().size
	var p := get_viewport().get_canvas_transform() * goal.global_position
	var screen := Rect2(Vector2.ZERO, vp)
	if screen.grow(-INSIDE_PAD).has_point(p):
		_update_cover(p, screen)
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


## T96f: Goal(화면 점 p)이 HUD 사각형에 가려졌으면 그 사각형 바깥 변에 화살표를 둔다.
func _update_cover(p: Vector2, screen: Rect2) -> void:
	var stage := _stage()
	if stage == null or stage.get("finished"):
		return
	var hud := stage.get_node_or_null("HUD")
	if hud == null or not hud.has_method("goal_cover_rects"):
		return
	var rects: Array[Rect2] = hud.goal_cover_rects()
	for r in rects:
		if not r.grow(COVER_PAD).has_point(p):
			continue
		# 네 변 후보(바깥으로 SIZE + GAP 떨어진 촉 자리) 중 Goal에서 가장 가깝고, 화면 안이며, 다른 가림 사각형 밖인 것.
		var out := r.grow(COVER_GAP)
		var cands := [
			[Vector2(p.x, out.position.y), Vector2.DOWN],
			[Vector2(p.x, out.end.y), Vector2.UP],
			[Vector2(out.position.x, p.y), Vector2.RIGHT],
			[Vector2(out.end.x, p.y), Vector2.LEFT],
		]
		cands.sort_custom(func(a, b) -> bool: return (a[0] as Vector2).distance_to(p) < (b[0] as Vector2).distance_to(p))
		for cand in cands:
			var tip: Vector2 = cand[0]
			var dir: Vector2 = cand[1]
			var tail := tip - dir * (SIZE + 22.0)
			if not screen.grow(-4.0).has_point(tail) or not screen.grow(-4.0).has_point(tip):
				continue
			var blocked := false
			for o in rects:
				if o != r and (o.has_point(tip) or o.has_point(tail)):
					blocked = true
					break
			if blocked:
				continue
			_tip = tip
			_dir = dir
			showing = true
			covered = true
			return
		return


func _stage() -> Node:
	# GoalArrowLayer는 스테이지 직속 자식이다.
	var layer := get_parent()
	return layer.get_parent() if layer else null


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
