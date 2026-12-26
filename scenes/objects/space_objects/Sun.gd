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
const LOOPS := 7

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
## 코로나 여유(몸체 바깥, px). 청색 거성(BlueGiant, T136b)이 바꾼다.
var corona_calm: float = BodyClass.CORONA_CALM
var corona_flare: float = BodyClass.CORONA_FLARE
var flare := 0.0
## 코로나 색(청색 거성이 흰-파랑으로 바꿈).
var col_corona := C_CORONA
var col_edge := C_EDGE
var col_hot := C_HOT
var _frame := 0


func _ready() -> void:
	add_to_group(Gravity.GROUP)
	add_to_group("sim_mover")
	add_to_group(GROUP)
	var sp := get_node_or_null("Sprite") as Sprite2D
	if sp:
		sp.scale = Vector2.ONE * body_radius / SVG_BODY_RADIUS
	BodyClass.apply_viz(get_node_or_null("GravityViz"), viz_spec())
	_update(0)


## 영향권 링 표(청색 거성이 덮어씀).
func viz_spec() -> Dictionary:
	return BodyClass.SUN


static func frames_of(seconds: float) -> int:
	return int(round(seconds * 60.0))


## frame의 플레어 세기 0~1(시뮬 sim14.corona_r와 같은 식).
func flare_at(frame: int) -> float:
	var period := frames_of(flare_period_seconds)
	if period <= 0:
		return 0.0
	var on_f := flare_on_frames()
	var k := posmod(frame + frames_of(phase_seconds), period)
	if k >= on_f:
		return 0.0
	return clampf(float(mini(k, on_f - k)) / BodyClass.FLARE_RAMP, 0.0, 1.0)


## 플레어 켜짐 길이(프레임). 청색 거성이 덮어쓴다.
func flare_on_frames() -> int:
	return frames_of(flare_on_seconds)


func corona_radius_at(frame: int) -> float:
	return body_radius + lerpf(corona_calm, corona_flare, flare_at(frame))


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
	_draw_corona(r, b)
	_draw_extra(r)
	if flare <= 0.0:
		return
	# 플레어 고리: 몸체 표면에서 솟는 큰 반원 호들(발 사이 0.5 rad). 높이는 플레어 세기에 비례, 코로나 안에 머문다.
	for i in LOOPS:
		var a := i * TAU / LOOPS + 0.3 * sin(i * 2.1)
		var h := (r - b) * 0.8 * (0.75 + 0.25 * sin(_frame * 0.06 + i * 1.7))
		var foot := 0.25
		var pts := PackedVector2Array()
		for k in 17:
			var u := k / 16.0
			var ang := a - foot + 2.0 * foot * u
			pts.append(Vector2.from_angle(ang) * (b - 2.0 + h * sin(u * PI)))
		draw_polyline(pts, Color(col_edge, 0.25 * flare), 7.0, true)
		draw_polyline(pts, Color(col_hot, 0.85 * flare), 2.5, true)


## 강화판 표시 자리(BlueGiant가 덮어씀). 원본은 없음.
func _draw_extra(_r: float) -> void:
	pass


## 코로나 빛 + 경계 링(조석 거성 BlueGiant가 물방울로 덮어씀).
func _draw_corona(r: float, b: float) -> void:
	# 얇은 반투명 원을 촘촘히 겹쳐 가장자리로 옅어지는 빛(띠가 보이지 않게 단계를 잘게).
	for i in 16:
		var rr := lerpf(r, b, i / 16.0)
		draw_circle(Vector2.ZERO, rr, Color(col_corona, 0.035 + 0.02 * flare))
	# 바깥 옅은 빛(장식, 판정 밖).
	draw_arc(Vector2.ZERO, r + 5.0, 0.0, TAU, 96, Color(col_corona, 0.1), 6.0, true)
	# 경계 링 = 닿으면 실패하는 곳. 플레어 때 주황으로 굵어진다.
	var edge := col_corona.lerp(col_edge, flare)
	draw_arc(Vector2.ZERO, r, 0.0, TAU, 128, Color(edge, 0.7 + 0.25 * flare), 2.0 + 1.5 * flare, true)
