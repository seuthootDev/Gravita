extends Node2D

## 붕괴 블랙홀(T161a, 150 중심 초강화판 — 초대질량의 초강화판). 설계 docs/superpowers/specs/2026-12-25-stage150-collapse-design.md.
## frame 0부터 자란다: 나이 u → k = u / limit_f, 지평선·영향권·세기를 k로 선형(BodyClass.COLLAPSE 시작값 → 끝값).
##   피날레 전 u = frame(k ≤ 1). 피날레 진입 다음 프레임부터 u = finale_u + (frame − 진입 frame), k ≤ grow_max(진입 기준 → 출발 ±6f에도 같음).
## 상태는 StageBase._apply_collapse()가 sim_tick 뒤에 정하고(update_state), 삼킴·지평선·시간 초과 판정도 StageBase가 한다.
## 아이템 대상 아님(판의 시계). 시뮬 sim44 lay['collapse']와 같은 식.

const GROUP := "collapse"
const SVG_BODY := 100.0  # blackhole_collapse.svg 몸 반지름

@export var body0: float = BodyClass.COLLAPSE["body0"]
@export var body1: float = BodyClass.COLLAPSE["body1"]
@export var radius0: float = BodyClass.COLLAPSE["radius0"]
@export var radius1: float = BodyClass.COLLAPSE["radius1"]
@export var strength0: float = BodyClass.COLLAPSE["strength0"]
@export var strength1: float = BodyClass.COLLAPSE["strength1"]
## 제한 시간(초): 이 나이에 다 자라고, 그때까지 피날레에 못 들어가면 COLLAPSE.
@export var limit_seconds: float = BodyClass.COLLAPSE["limit_seconds"]
## 피날레 진입 프레임에 둘 나이(초, 설계한 진입 때). 0 이하 = limit_seconds × 0.9.
@export var finale_u_seconds := 0.0
@export var grow_max: float = BodyClass.COLLAPSE["grow_max"]
## 피날레 진입 뒤 나이가 실제 시간의 몇 배로 흐르나(T162d, 150 = 블랙홀이 피날레 동안 빠르게 자라 Goal 쪽까지 끌어당김). 1 = 그대로.
@export var finale_rate := 1.0
## 흰 번짐(그림만): 피날레 중 Goal 거리가 이 안이면 번지기 시작해 Goal에서 100%.
@export var whiteout_distance := 420.0
## 흰 번짐이 시작될 수 있는 피날레 경과 시간(초, INBOX 2026-12-28 01:20). 그 전에 Goal 곁을 지나도 번지지 않고, 한 번 시작하면 줄지 않음(실패 때만 되돌림).
## 0 = 진입부터(옛 동작, 줄지 않음만 새로). 150 = 8초(중간에 Goal 263px 곁을 지나는 고리 뒤, 마지막 접근은 11초쯤).
@export var whiteout_after_seconds := 0.0
## T162a 층마다 이어 자람: 이중 테서랙트 본 맵 1·2·3(층 0·1·2)의 시작 나이(초). 피날레 전 나이 = 시작 나이 + 층 frame.
## 비면 0(옛 동작). 방은 그 층 frame을 이어 가므로 같은 시작 나이. 시뮬 sim44 lay['collapse']['age0'](초, 층마다 run).
@export var layer_age_seconds := PackedFloat32Array()
## INBOX 2026-12-28 02:40 피날레 끝 몸체 급격히 커짐(그림만): 피날레 경과 이 시간(초) 뒤부터 보이는 몸이 커진다. 0 이하 = 안 커짐.
## 지평선·중력·삼킴은 그대로 — Sprite 크기만(StageBase._collapse_surge가 surge를 정함).
@export var surge_after_seconds := 0.0
## 커지는 데 걸리는 시간(초): 1 − (1 − t)³(처음이 가장 빠름)으로 상한까지.
@export var surge_seconds := 1.5

## 지금 층의 시작 나이(프레임) — StageBase._reset_layer가 set_layer로 정함.
var age0 := 0

var gravity_strength := 0.0
var gravity_radius := 0.0
var gravity_min_dist: float = BodyClass.COLLAPSE["min_dist"]
var horizon := 0.0
var k := 0.0
var _ring_shown := true
## 보이는 몸 반지름(그림만, 0 = 지평선). StageBase._collapse_surge가 정하고 실패·피날레 밖이면 0.
var surge := 0.0


func _ready() -> void:
	set_layer(0)
	update_state(0, false, 0)
	if Engine.is_editor_hint():
		return
	add_to_group(Gravity.GROUP)
	add_to_group(GROUP)


func limit_frames() -> int:
	return roundi(limit_seconds * 60.0)


## 본 맵 층 i(0·1·2)의 시작 나이로.
func set_layer(i: int) -> void:
	age0 = roundi(layer_age_seconds[i] * 60.0) if i >= 0 and i < layer_age_seconds.size() else 0


## 피날레 전 나이 ≥ 제한(COLLAPSE).
func timed_out(frame: int) -> bool:
	return frame + age0 >= limit_frames()


func finale_u() -> int:
	return roundi((finale_u_seconds if finale_u_seconds > 0.0 else limit_seconds * 0.9) * 60.0)


## frame의 상태. fin = 피날레가 이미 켜졌나(이 프레임 전 진입), fe = 진입 frame.
func update_state(frame: int, fin: bool, fe: int) -> void:
	var lf := maxf(float(limit_frames()), 1.0)
	if fin:
		k = minf((float(finale_u()) + float(frame - fe) * finale_rate) / lf, grow_max)
	else:
		k = minf(float(frame + age0) / lf, 1.0)
	horizon = body0 + (body1 - body0) * k
	gravity_radius = radius0 + (radius1 - radius0) * k
	gravity_strength = strength0 + (strength1 - strength0) * k
	_apply_sprite()
	var viz := get_node_or_null("GravityViz")
	if viz and "radius" in viz and absf(viz.radius - gravity_radius) > 0.5:
		viz.radius = gravity_radius
		viz.queue_redraw()
	if (k < 1.0) != _ring_shown:  # 점선 원은 피날레 전/후로만 바뀜 — 매 프레임 다시 그리지 않음(렉, INBOX 2026-12-28 01:20)
		_ring_shown = k < 1.0
		queue_redraw()


## 보이는 몸 반지름(그림만): 지평선과 surge 중 큰 것.
func shown_body() -> float:
	return maxf(horizon, surge)


func set_surge(r: float) -> void:
	if absf(r - surge) > 0.01:
		surge = r
		_apply_sprite()


func _apply_sprite() -> void:
	var sp := get_node_or_null("Sprite2D") as Sprite2D
	if sp:
		sp.scale = Vector2.ONE * (shown_body() / SVG_BODY)


## 그림(blackhole_collapse.svg)이 world 방향 dir로 몸 반지름의 몇 배까지 뻗나: 기운 강착원반(−14°, 반축 2.13·0.67, 바깥 띠 포함)과 빛무리 1.5 중 큰 것.
func extent_factor(dir: Vector2) -> float:
	if dir.length_squared() < 1e-6:
		return 2.13
	var a := dir.angle() - rotation - deg_to_rad(-14.0)
	var ca := cos(a)
	var sa := sin(a)
	var rho := 1.0 / sqrt(ca * ca / (2.13 * 2.13) + sa * sa / (0.67 * 0.67))
	return maxf(rho, 1.5)


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)


## 중심이 지평선 안인가(우주선 중심).
func swallows_point(p: Vector2) -> bool:
	return p.distance_to(global_position) < horizon


## 남은 시간 = 크기: 다 자란 지평선 자리에 옅은 주황 점선 원(피날레 전만).
func _draw() -> void:
	if k >= 1.0:
		return
	var n := 72
	for i in n:
		if i % 2 == 1:
			continue
		var a0 := TAU * i / n
		draw_arc(Vector2.ZERO, body1, a0, a0 + TAU / n, 4, Color(BodyClass.COLLAPSE_ACC, 0.45), 2.0, true)
