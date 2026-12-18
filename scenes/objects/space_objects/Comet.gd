extends "res://scenes/objects/space_objects/DriftObstacle.gd"

## 혜성(T141a, 소행성의 강화판): 몸통·표류는 소행성 그대로(자식 Hazard = HAZARD), 꼬리 = 중심에서 진행 반대 방향
## 선분 BodyClass.COMET_TAIL_LEN, 우주선 중심 거리 < COMET_TAIL_HALF면 StageBase._apply_hazards가 COMET.
## 꼬리 방향 = 이 프레임 속도(직선 표류 = drift_velocity, 궤도 = 접선)의 반대. 능력 무효 아이템이면 꼬리 없음(= 소행성).
## 시뮬 sim36 `comet` 항목과 같은 식.

const GROUP := "comet"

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


## 연출 시계(그리기 전용, 프레임 시간). 위치·판정은 sim_tick의 _t만 쓰므로 리플레이·시뮬 결정론과 무관.
var _fx_t := 0.0

const C_HOT := Color(0.94, 0.99, 1.0)
const C_TEAL := Color(0.45, 0.95, 1.0)
const C_COOL := Color(0.22, 0.30, 0.85)
const C_VIOLET := Color(0.45, 0.25, 0.80)
const SPARKS := 28


func _process(delta: float) -> void:
	if not ability_on:
		return
	_fx_t += delta
	queue_redraw()


## 0~1 해시(상태 없는 입자용).
static func _h(x: float) -> float:
	return fposmod(sin(x * 12.9898 + 78.233) * 43758.5453, 1.0)


## 머리(0) → 끝(1) 식어 가는 색.
static func _cool(k: float) -> Color:
	if k < 0.35:
		return C_HOT.lerp(C_TEAL, k / 0.35)
	if k < 0.75:
		return C_TEAL.lerp(C_COOL, (k - 0.35) / 0.4)
	return C_COOL.lerp(C_VIOLET, (k - 0.75) / 0.25)


## 띠 하나(머리 → 끝): 점마다 반폭 w(k)·중심 가로 이탈·색. 꼭짓점 색 폴리곤이라 원 겹 자국이 없다.
func _ribbon(d: Vector2, nrm: Vector2, length: float, n: int, w: Callable, off: Callable, col: Callable) -> void:
	var top := PackedVector2Array()
	var bot := PackedVector2Array()
	var ct := PackedColorArray()
	var cb := PackedColorArray()
	for i in n + 1:
		var k := float(i) / n
		var c: Vector2 = d * (length * k) + nrm * float(off.call(k))
		var hw: float = w.call(k)
		top.append(c + nrm * hw)
		bot.append(c - nrm * hw)
		var cc: Color = col.call(k)
		ct.append(cc)
		cb.append(cc)
	bot.reverse()
	cb.reverse()
	top.append_array(bot)
	ct.append_array(cb)
	draw_polygon(top, ct)


## 꼬리(INBOX 2026-12-19): 먼지 꼬리(살짝 휜 옅은 띠) + 판정 띠(반폭 그대로, 가장자리 깜빡임) + 안쪽 불꽃 + 이온 심(가장 밝은 줄, 길이 140 끝까지)
## + 떨어져 나가는 불티 + 일렁이는 코마. `<filter>` 없이 반투명 폴리곤·원만. 무효면 아무것도 안 그림(= 소행성).
func _draw() -> void:
	if not ability_on:
		return
	var d := tail_dir()
	var nrm := Vector2(-d.y, d.x)
	var L := BodyClass.COMET_TAIL_LEN
	var H := BodyClass.COMET_TAIL_HALF
	var t := _fx_t
	var n := 36
	# 먼지 꼬리 — 끝으로 갈수록 한쪽으로 휨(끝 가로 이탈 ≤ 5px), 보라로 식음, 길이 깜빡임
	_ribbon(d, nrm, L * (0.9 + 0.05 * sin(t * 2.3)), n,
		func(k): return H * lerpf(0.7, 1.2, k) * (1.0 + 0.15 * sin(t * 5.0 + k * 11.0)),
		func(k): return 5.0 * k * k + 1.2 * k * sin(t * 3.1 + k * 7.0),
		func(k): return Color(_cool(0.3 + 0.7 * k), 0.10 * (1.0 - k) * minf(1.0, k * 8.0)))
	# 판정 띠 — 반폭 H, 가장자리만 깜빡이고 끝(140)까지 남음
	_ribbon(d, nrm, L, n,
		func(k): return H * (0.88 + 0.12 * sin(t * 9.0 - k * 14.0) * sin(t * 4.3 + k * 5.0)),
		func(_k): return 0.0,
		func(k): return Color(_cool(0.35 + 0.65 * k), 0.20 - 0.11 * k))
	# 판정 띠 끝 반원 캡(판정 = 캡슐) — 띠와 겹치지 않게 바깥 반원만
	var cap := PackedVector2Array()
	var rc := H * 0.88
	for j in 13:
		var ang := -PI / 2 + PI * float(j) / 12.0
		cap.append(d * L + (d * cos(ang) + nrm * sin(ang)) * rc)
	draw_colored_polygon(cap, Color(_cool(1.0), 0.09))
	# 안쪽 불꽃 — 혀처럼 날름거림
	_ribbon(d, nrm, L * (0.93 + 0.07 * sin(t * 6.3)), n,
		func(k): return H * lerpf(0.65, 0.25, k) * (0.75 + 0.25 * sin(t * 11.0 - k * 17.0)),
		func(k): return 1.5 * k * sin(t * 7.0 - k * 9.0),
		func(k): return Color(_cool(k * 0.9), 0.38 * (1.0 - 0.75 * k)))
	# 이온 심 — 가장 밝은 줄, 끝까지 보임
	_ribbon(d, nrm, L, n,
		func(k): return lerpf(3.2, 0.8, k) * (0.8 + 0.2 * sin(t * 13.0 - k * 20.0)),
		func(k): return 1.5 * k * sin(t * 7.0 - k * 9.0),
		func(k): return Color(_cool(k * 0.75), 0.95 - 0.6 * k))
	# 불티: 머리에서 뒤로 흩어지며 식고 사라짐
	for i in SPARKS:
		var life := 0.9 + 0.5 * _h(float(i) * 3.7)
		var ph := t + float(i) * life / SPARKS * 2.3
		var cyc := floorf(ph / life)
		var a := fposmod(ph, life) / life
		var sd := float(i) * 17.3 + cyc * 5.1
		var reach := L * (0.55 + 0.4 * _h(sd))
		var side := (_h(sd + 1.0) * 2.0 - 1.0) * H * 0.8
		var p := d * (6.0 + reach * a) + nrm * (side * sqrt(a) + 1.5 * sin(t * 6.0 + float(i)))
		var col := _cool(a * 0.95)
		draw_circle(p, lerpf(3.0, 0.9, a) * (0.7 + 0.6 * _h(sd + 2.0)), Color(col, 1.0 * (1.0 - a) * (0.6 + 0.4 * sin(t * 20.0 + float(i) * 2.0))))
	# 코마: 머리 빛무리 일렁임
	var br := 1.0 + 0.08 * sin(t * 4.1) + 0.05 * sin(t * 9.7)
	draw_circle(d * 3.0, 26.0 * br, Color(C_TEAL, 0.07))
	draw_circle(d * 2.0, 19.0 * br, Color(C_TEAL, 0.12))
	draw_circle(Vector2.ZERO, 14.0 * (2.0 - br), Color(C_HOT, 0.16))
