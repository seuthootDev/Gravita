extends "res://scenes/objects/space_objects/Sun.gd"

## 청색 거성(T136b, 태양의 강화판): 수치 = BodyClass.BLUE_GIANT(몸체·영향권 × GIANT_SCALE, 세기 1,750만),
## 코로나 여유 = CORONA_CALM·FLARE × GIANT_SCALE, 플레어 켜짐 프레임 × GIANT_FLARE(주기 그대로).
## 능력 무효 아이템(is_ability_object)이 걸리면 태양 수치(세기·영향권·코로나 여유·플레어 길이) — 몸체 크기는 그대로.
## 시뮬 sim35 `sun` 항목 strong=True와 같은 식.
## T161i 조석 거성(hyper): 붕괴 블랙홀이 있으면 코로나 = 원 + 블랙홀 쪽 끝점(중심에서 R × m, m = TIDAL_TIP0 + TIDAL_TIP1 × min(k, 1))의
## 볼록 껍질(물방울). StageBase._apply_collapse가 collapse_update(h)로 방향·m을 넣는다. 능력 무효·블랙홀 없음 = 원. 중력은 원 그대로.
## 청색 거성은 모두 붕괴 블랙홀에 삼켜짐(collapse_body = 몸체). 시뮬 sim44 sun 항목 hyper=True(_tear).

const C_G_CORONA := Color(0.62, 0.82, 1.0)
const C_G_EDGE := Color(0.45, 0.62, 1.0)
const C_G_HOT := Color(0.92, 0.97, 1.0)
const C_T_CORONA := Color(1.0, 0.647, 0.314)  # 주황 ACC (255,165,80)
const C_T_EDGE := Color(1.0, 0.45, 0.2)
const C_T_HOT := Color(1.0, 0.9, 0.75)

## 조석 거성(T161i). 그림은 프리팹 TidalGiant.tscn(검은 몸 + 주황).
@export var hyper := false:
	set(value):
		hyper = value
		_apply_strength()

## 물방울 꼬리 방향(단위, 전역)과 배수 m. m = 0이면 원(블랙홀 없음·무효).
var tidal_dir := Vector2.ZERO
var tidal_m := 0.0

var ability_on := true:
	set(value):
		ability_on = value
		_apply_strength()


func _init() -> void:
	body_radius = BodyClass.BLUE_GIANT["body"]
	_apply_strength()


func is_ability_object() -> bool:
	return true


func viz_spec() -> Dictionary:
	return BodyClass.BLUE_GIANT if ability_on else BodyClass.SUN


func flare_on_frames() -> int:
	var f := frames_of(flare_on_seconds)
	return roundi(f * BodyClass.GIANT_FLARE) if ability_on else f


func _apply_strength() -> void:
	var spec: Dictionary = BodyClass.BLUE_GIANT if ability_on else BodyClass.SUN
	gravity_strength = spec["strength"]
	gravity_radius = spec["radius"]
	gravity_min_dist = spec["min_dist"]
	var k := BodyClass.GIANT_SCALE if ability_on else 1.0
	corona_calm = BodyClass.CORONA_CALM * k
	corona_flare = BodyClass.CORONA_FLARE * k
	col_corona = C_G_CORONA if ability_on else C_G_CORONA.lerp(Color(0.7, 0.72, 0.8), 0.5)
	col_edge = C_G_EDGE
	col_hot = C_G_HOT
	if hyper:
		col_corona = C_T_CORONA if ability_on else C_T_CORONA.lerp(Color(0.7, 0.72, 0.8), 0.5)
		col_edge = C_T_EDGE
		col_hot = C_T_HOT
	if is_inside_tree():
		BodyClass.apply_viz(get_node_or_null("GravityViz"), viz_spec())
		_update(_frame)


## 강화 표시: 코로나 경계 바깥 끊긴 링(용암·액체질소와 같은 말투). 능력 무효면 끔.
func _draw_extra(r: float) -> void:
	if not ability_on or hyper:  # 조석 거성은 검은 몸 + 주황 코로나가 강화 표시
		return
	for i in 24:
		var a0 := i * TAU / 24.0
		draw_arc(Vector2.ZERO, r + 8.0, a0, a0 + TAU / 48.0, 6, Color(col_edge, 0.6), 2.0, true)


## 붕괴 블랙홀에 삼켜질 몸(T161i, 청색 거성 전부).
func collapse_body() -> float:
	return body_radius


## StageBase._apply_collapse(이번 프레임 지평선 뒤, hazards 전): 물방울 방향·배수.
func collapse_update(h: Node) -> void:
	var d: Vector2 = h.global_position - global_position
	if not hyper or not ability_on or d.length() <= 1e-6:
		tidal_m = 0.0
	else:
		tidal_dir = d.normalized()
		tidal_m = BodyClass.TIDAL_TIP0 + BodyClass.TIDAL_TIP1 * minf(float(h.k), 1.0)
	queue_redraw()


## 물방울 꼭짓점(로컬): [끝점 T, 접점 P1, 접점 P2], 반지름 r 기준.
func tear_points(r: float) -> PackedVector2Array:
	var ca := 1.0 / tidal_m
	var sa := sqrt(1.0 - ca * ca)
	var u := tidal_dir
	var n := Vector2(-u.y, u.x)
	return PackedVector2Array([u * r * tidal_m, r * (u * ca + n * sa), r * (u * ca - n * sa)])


static func _cross(a: Vector2, b: Vector2, p: Vector2) -> float:
	return (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)


static func _xseg(a: Vector2, b: Vector2, p: Vector2, q: Vector2) -> bool:
	return _cross(a, b, p) * _cross(a, b, q) < 0.0 and _cross(p, q, a) * _cross(p, q, b) < 0.0


## 원본 판정(선체 축 선분까지 거리 < R) 또는 축 선분이 물방울 삼각형(T, P1, P2)과 만남. 시뮬 sim44 _tear와 같은 식.
func corona_hits(ship: Node2D) -> bool:
	if super(ship):
		return true
	if tidal_m <= 1.0:
		return false
	var dir := Vector2.from_angle(ship.rotation)
	var o := ship.global_position + dir * BodyClass.SHIP_HULL_OFFSET_X
	var half := BodyClass.SHIP_HULL_LENGTH * 0.5 - BodyClass.SHIP_HULL_RADIUS
	var a := o - dir * half
	var b := o + dir * half
	var tp := tear_points(corona_radius)
	var t := tp[0] + global_position
	var p1 := tp[1] + global_position
	var p2 := tp[2] + global_position
	var e1 := _cross(t, p1, a)
	var e2 := _cross(p1, p2, a)
	var e3 := _cross(p2, t, a)
	if (e1 > 0.0 and e2 > 0.0 and e3 > 0.0) or (e1 < 0.0 and e2 < 0.0 and e3 < 0.0):
		return true
	return _xseg(a, b, t, p1) or _xseg(a, b, t, p2)


## 물방울 윤곽(로컬): 접점 P1에서 블랙홀 반대쪽 호를 돌아 P2, 끝점 T.
func _tear_outline(r: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var th := tidal_dir.angle()
	var al := acos(1.0 / tidal_m)
	var n := 40
	for i in n + 1:
		pts.append(Vector2.from_angle(th + al + (TAU - 2.0 * al) * i / n) * r)
	pts.append(tidal_dir * r * tidal_m)
	return pts


## 조석 거성: 원 대신 물방울을 반투명으로 겹친 빛 + 윤곽 경계선(닿으면 실패).
func _draw_corona(r: float, b: float) -> void:
	if tidal_m <= 1.0:
		super(r, b)
		return
	# 16겹을 삼각형 배열 한 번으로(렉 2026-12-28): 윤곽이 볼록이라 부채꼴로 나누면 겹마다 새로 쪼개던 것과 같은 그림.
	var unit := _tear_outline(1.0)
	var np := unit.size()
	var pts := PackedVector2Array()
	var idx := PackedInt32Array()
	for i in 16:
		var rr := lerpf(r, b, i / 16.0)
		for p in unit:
			pts.append(p * rr)
		for k in range(1, np - 1):
			idx.append(i * np)
			idx.append(i * np + k)
			idx.append(i * np + k + 1)
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), idx, pts, PackedColorArray([Color(col_corona, 0.035 + 0.02 * flare)]))
	var out := _tear_outline(r + 5.0)
	out.append(out[0])
	draw_polyline(out, Color(col_corona, 0.1), 6.0, true)
	var edge := col_corona.lerp(col_edge, flare)
	var ol := _tear_outline(r)
	ol.append(ol[0])
	draw_polyline(ol, Color(edge, 0.7 + 0.25 * flare), 2.0 + 1.5 * flare, true)
