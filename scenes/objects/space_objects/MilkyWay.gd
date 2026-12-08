extends Node2D

## 은하수 길(T64, 단원 7): 맵 위 빛의 띠(곡선 레일). 입구(첫 조절점) 원에 우주선 중심이 닿으면 탄다(속도 조건 없음, 한 판 한 번).
## 길 위에서는 중력을 받지 않고 추진은 길 위 속력만 올린다(상한 = 우주선 max_speed). 끝(마지막 조절점)을 지나면
## 끝 접선 방향·같은 속력으로 내린다. 길 위 장애물(Area)은 그대로 닿는다. 이동은 Ship.ride_step, 탑승은 ship_contact
## (StageBase가 출발 뒤 매 프레임 sim_step 다음에 부른다, Area 지연 없음 — 시뮬 sim15와 같은 프레임).
## 길 = 조절점 → 균일 Catmull-Rom(끝 점 복제) → MILKY_SUBDIV 분할 폴리라인 + 누적 길이(Path2D 안 씀, 시뮬과 같은 식).
## 노드는 돌리거나 키우지 않는다(점 = global_position + 오프셋). 웜홀 끝점을 길 위에 두지 않는다.

const C_BAND := Color(0.72, 0.66, 1.0)
const C_CORE := Color(0.93, 0.92, 1.0)
const C_DOT := Color(1.0, 0.97, 0.86)
## 흐르는 별 점: 간격(px), 흐름 속력(px/초, 보이기만).
const DOT_GAP := 34.0
const DOT_FLOW := 70.0
## 입구 그림(milkyway_gate.svg) 고리 반경(viewBox 96, 중심 48).
const SVG_GATE_RADIUS := 30.0

## 조절점(노드 기준 오프셋). 첫 점 = 입구, 끝 점 = 출구. 2개 이상.
@export var points := PackedVector2Array([Vector2.ZERO, Vector2(200, 0)])

var used := false
var length := 0.0
var _poly := PackedVector2Array()  # 노드 기준
var _cum := PackedFloat64Array()
var _t := 0.0


func _ready() -> void:
	add_to_group("ship_contact")  # StageBase.CONTACT_GROUP
	add_to_group("sim_mover")
	_build()
	var gate := get_node_or_null("Gate") as Node2D
	if gate:
		gate.position = _poly[0]
		gate.scale = Vector2.ONE * BodyClass.MILKY_GATE_RADIUS / SVG_GATE_RADIUS * 1.15
	queue_redraw()


## 균일 Catmull-Rom: 0.5·(2a + (b − p)u + (2p − 5a + 4b − q)u² + (−p + 3a − 3b + q)u³). 끝 점은 복제.
func _build() -> void:
	_poly = PackedVector2Array()
	var n := points.size()
	_poly.append(points[0])
	for i in n - 1:
		var p := points[maxi(i - 1, 0)]
		var a := points[i]
		var b := points[i + 1]
		var q := points[mini(i + 2, n - 1)]
		for k in range(1, BodyClass.MILKY_SUBDIV + 1):
			var u := float(k) / BodyClass.MILKY_SUBDIV
			var u2 := u * u
			var u3 := u2 * u
			_poly.append(0.5 * (2.0 * a + (b - p) * u + (2.0 * p - 5.0 * a + 4.0 * b - q) * u2 + (-p + 3.0 * a - 3.0 * b + q) * u3))
	_cum = PackedFloat64Array([0.0])
	for i in range(1, _poly.size()):
		_cum.append(_cum[i - 1] + (_poly[i] - _poly[i - 1]).length())
	length = _cum[_cum.size() - 1]


func entry_point() -> Vector2:
	return global_position + _poly[0]


## 길이 s에서의 [전역 위치, 접선 방향]. s는 0 ~ length(넘으면 끝 점).
func sample(s: float) -> Array:
	var last := _poly.size() - 1
	var i := 1
	while i < last and _cum[i] <= s:
		i += 1
	var seg := _poly[i] - _poly[i - 1]
	var dir := seg.normalized()
	var u := clampf((s - _cum[i - 1]) / maxf(_cum[i] - _cum[i - 1], 1e-9), 0.0, 1.0)
	return [global_position + _poly[i - 1] + seg * u, dir]


func end_point() -> Vector2:
	return global_position + _poly[_poly.size() - 1]


func end_dir() -> Vector2:
	var last := _poly.size() - 1
	return (_poly[last] - _poly[last - 1]).normalized()


func ship_contact(ship: Node2D, _frame: int) -> void:
	if used:
		return
	if ship.global_position.distance_to(entry_point()) >= BodyClass.MILKY_GATE_RADIUS + BodyClass.SHIP_REACH_RADIUS:
		return
	used = true
	ship.board(self)


func sim_tick(t: float) -> void:
	_t = t
	var gate := get_node_or_null("Gate") as Node2D
	if gate:
		gate.rotation = -t * 1.2
	queue_redraw()


## 띠: 넓고 옅은 빛 3겹 + 밝은 심선. 흐르는 별 점이 입구 → 출구로 움직여 방향을 보여 준다. 출구에는 화살촉.
func _draw() -> void:
	if _poly.size() < 2:
		return
	draw_polyline(_poly, Color(C_BAND, 0.06), 30.0, true)
	draw_polyline(_poly, Color(C_BAND, 0.10), 18.0, true)
	draw_polyline(_poly, Color(C_BAND, 0.18), 9.0, true)
	draw_polyline(_poly, Color(C_CORE, 0.55), 2.0, true)
	var off := fposmod(_t * DOT_FLOW, DOT_GAP)
	var s := off
	var k := 0
	while s < length:
		var sm: Array = sample(s)
		var pos: Vector2 = sm[0] - global_position
		var tw := 0.6 + 0.4 * sin(_t * 3.0 + k * 1.9)
		var r := 2.2 if k % 3 == 0 else 1.5
		draw_circle(pos, r + 2.0, Color(C_DOT, 0.18 * tw))
		draw_circle(pos, r, Color(C_DOT, 0.9 * tw))
		s += DOT_GAP
		k += 1
	# 출구 화살촉(내리는 방향).
	var e := _poly[_poly.size() - 1]
	var d := end_dir()
	var nrm := d.orthogonal()
	var tip := e + d * 14.0
	draw_colored_polygon(PackedVector2Array([tip, e - d * 4.0 + nrm * 9.0, e - d * 4.0 - nrm * 9.0]), Color(C_CORE, 0.75))
	draw_arc(e, 12.0, 0.0, TAU, 40, Color(C_BAND, 0.45), 2.0, true)
