extends "res://scenes/objects/space_objects/DriftObstacle.gd"

## 혜성(T141a, 소행성의 강화판): 몸통·표류는 소행성 그대로(자식 Hazard = HAZARD), 꼬리 = 중심에서 진행 반대 방향
## 선분 BodyClass.COMET_TAIL_LEN, 우주선 중심 거리 < COMET_TAIL_HALF면 StageBase._apply_hazards가 COMET.
## 꼬리 방향 = 이 프레임 속도(직선 표류 = drift_velocity, 궤도 = 접선)의 반대. 능력 무효 아이템이면 꼬리 없음(= 소행성).
## 시뮬 sim36 `comet` 항목과 같은 식.

const GROUP := "comet"
const C_TAIL := Color(0.55, 0.82, 1.0)
const C_CORE := Color(0.88, 0.96, 1.0)

var ability_on := true:
	set(value):
		ability_on = value
		queue_redraw()

## ItemMark·HUD 클릭 크기.
var body_radius := 14.0


func _ready() -> void:
	super._ready()
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)
	add_to_group("item_target")


func is_ability_object() -> bool:
	return true


## 꼬리 방향(단위 벡터, 진행 반대).
func tail_dir() -> Vector2:
	var v := drift_velocity
	if use_orbit:
		var a := phase_rad + orbit_speed * _t
		v = Vector2(-sin(a), cos(a)) * signf(orbit_speed)
	return -v.normalized() if v.length() > 1e-6 else Vector2.LEFT


var _t := 0.0


func sim_tick(t: float) -> void:
	_t = t
	super.sim_tick(t)
	queue_redraw()


## 우주선 중심이 꼬리 띠 안인가.
func tail_hits(pos: Vector2) -> bool:
	if not ability_on:
		return false
	var d := tail_dir()
	var rel := pos - global_position
	var along := clampf(rel.dot(d), 0.0, BodyClass.COMET_TAIL_LEN)
	return rel.distance_to(d * along) < BodyClass.COMET_TAIL_HALF


## 꼬리: 판정 띠(반폭 그대로) 옅은 원 겹 + 가늘어지는 밝은 심. `<filter>` 없이 반투명 원만.
func _draw() -> void:
	if not ability_on:
		return
	var d := tail_dir()
	var n := 40
	for i in n + 1:
		var k := float(i) / n
		var c := d * (BodyClass.COMET_TAIL_LEN * k)
		draw_circle(c, BodyClass.COMET_TAIL_HALF, Color(C_TAIL, 0.16 * (1.0 - 0.6 * k)))
	for i in n + 1:
		var k := float(i) / n
		var c := d * (BodyClass.COMET_TAIL_LEN * k)
		draw_circle(c, lerpf(6.0, 1.5, k), Color(C_CORE, 0.55 * (1.0 - k)))
