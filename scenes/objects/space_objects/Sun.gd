extends Node2D

## 태양(T58, 단원 6): gravity_source + sim_mover + 그룹 `sun`. 중력은 BodyClass.SUN 한 줄(스테이지에서 덮어쓰지 않는다).
## 코로나 = 닿으면 실패(CORONA). 반경이 플레어 주기로 숨 쉰다: 평소 몸체 + CORONA_CALM, 플레어 때 몸체 + CORONA_FLARE.
## 플레어 판단은 펄서처럼 프레임 정수: k = posmod(frame + phase, period), k < on이면 s = clamp(min(k, on − k) / FLARE_RAMP, 0, 1).
## 판정은 StageBase._apply_hazards()가 corona_hits()로 한다(반경이 바뀌어 Area 대신 기하, 시뮬 sim14와 같은 식).
## 코로나·플레어 고리는 _draw, sim_tick(t)으로만 움직인다.

const GROUP := "sun"
## sun.svg 몸체 원 반경(viewBox 256, 중심 128).
const SVG_BODY_RADIUS := 112.0
const C_CORONA := Color(1.0, 0.78, 0.35)
const C_EDGE := Color(1.0, 0.55, 0.25)
const C_HOT := Color(1.0, 0.95, 0.7)
const LOOPS := 9

## 플레어 주기(초). 0이면 늘 잔잔하다.
@export var flare_period_seconds := 4.0
## 한 주기 안에서 플레어가 켜진 길이(초).
@export var flare_on_seconds := 1.2
## 시작 위상(초). frame 0이 주기의 어디인지.
@export var phase_seconds := 0.0

var gravity_strength: float = BodyClass.SUN["strength"]
var gravity_radius: float = BodyClass.SUN["radius"]
var gravity_min_dist: float = BodyClass.SUN["min_dist"]
## 그림 몸체 반경. HUD 아이템 링·클릭 판정(ItemMark)이 읽는다.
var body_radius: float = BodyClass.SUN["body"]
## 지금 코로나 반경(px)과 플레어 세기(0~1).
var corona_radius: float = body_radius + BodyClass.CORONA_CALM
var flare := 0.0
var _frame := 0


func _ready() -> void:
	add_to_group(Gravity.GROUP)
	add_to_group("sim_mover")
	add_to_group(GROUP)
	var sp := get_node_or_null("Sprite") as Sprite2D
	if sp:
		sp.scale = Vector2.ONE * body_radius / SVG_BODY_RADIUS
	BodyClass.apply_viz(get_node_or_null("GravityViz"), BodyClass.SUN)
	_update(0)


static func frames_of(seconds: float) -> int:
	return int(round(seconds * 60.0))


## frame의 플레어 세기 0~1(시뮬 sim14.corona_r와 같은 식).
func flare_at(frame: int) -> float:
	var period := frames_of(flare_period_seconds)
	if period <= 0:
		return 0.0
	var on_f := frames_of(flare_on_seconds)
	var k := posmod(frame + frames_of(phase_seconds), period)
	if k >= on_f:
		return 0.0
	return clampf(float(mini(k, on_f - k)) / BodyClass.FLARE_RAMP, 0.0, 1.0)


func corona_radius_at(frame: int) -> float:
	return body_radius + lerpf(BodyClass.CORONA_CALM, BodyClass.CORONA_FLARE, flare_at(frame))


func sim_tick(t: float) -> void:
	_update(int(round(t * 60.0)))


func _update(frame: int) -> void:
	_frame = frame
	flare = flare_at(frame)
	corona_radius = corona_radius_at(frame)
	var sp := get_node_or_null("Sprite") as Sprite2D
	if sp:
		sp.rotation = frame * 0.002
	queue_redraw()


## 선체 캡슐 축(앞코-꼬리 선분)이 코로나 안인가. 선체 반지름만큼 파고들어야 닿는다(관대한 판정).
func corona_hits(ship: Node2D) -> bool:
	var dir := Vector2.from_angle(ship.rotation)
	var o := ship.global_position + dir * BodyClass.SHIP_HULL_OFFSET_X
	var half := BodyClass.SHIP_HULL_LENGTH * 0.5 - BodyClass.SHIP_HULL_RADIUS
	var t := clampf((global_position - o).dot(dir), -half, half)
	return global_position.distance_to(o + dir * t) < corona_radius


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)


func get_gravity_radius() -> float:
	return gravity_radius


## 코로나: 몸체에서 코로나 반경까지 반투명 원을 겹친 빛(가장자리로 갈수록 옅음) + 판정 경계 링.
## 플레어 때는 링이 주황으로 밝아지고 가장자리에서 고리(호)들이 솟는다. 몸체 그림(자식 Sprite)이 위에 그려진다.
func _draw() -> void:
	var r := corona_radius
	var b := body_radius
	for i in 6:
		var rr := lerpf(b, r, (i + 1) / 6.0)
		draw_circle(Vector2.ZERO, rr, Color(C_CORONA, 0.07 + 0.05 * flare))
	# 바깥 옅은 빛(장식, 판정 밖).
	draw_arc(Vector2.ZERO, r + 6.0, 0.0, TAU, 96, Color(C_CORONA, 0.12), 8.0, true)
	# 경계 링 = 닿으면 실패하는 곳.
	var edge := C_CORONA.lerp(C_EDGE, flare)
	draw_arc(Vector2.ZERO, r, 0.0, TAU, 128, Color(edge, 0.75 + 0.2 * flare), 2.0 + 1.5 * flare, true)
	# 잔잔할 때도 가장자리를 천천히 도는 짧은 빛살(살아 있는 별).
	for i in 12:
		var a := i * TAU / 12.0 + _frame * 0.004
		draw_arc(Vector2.ZERO, r - 5.0, a, a + 0.18, 6, Color(C_HOT, 0.35), 1.5, true)
	if flare <= 0.0:
		return
	# 플레어 고리: 가장자리에서 솟는 반원 호들. 높이는 플레어 세기에 비례.
	for i in LOOPS:
		var a := i * TAU / LOOPS + 0.35 * sin(i * 2.1)
		var h := (BodyClass.CORONA_FLARE - BodyClass.CORONA_CALM) * 0.55 * flare * (0.7 + 0.3 * sin(_frame * 0.08 + i))
		var foot := 0.12
		var pts := PackedVector2Array()
		for k in 13:
			var u := k / 12.0
			var ang := a - foot + 2.0 * foot * u
			pts.append(Vector2.from_angle(ang) * (b + 18.0 + h * sin(u * PI)))
		draw_polyline(pts, Color(C_HOT, 0.75 * flare), 2.0, true)
		draw_polyline(pts, Color(C_EDGE, 0.3 * flare), 5.0, true)
