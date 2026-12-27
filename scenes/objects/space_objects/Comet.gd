extends "res://scenes/objects/space_objects/DriftObstacle.gd"

## 혜성(T141a, 소행성의 강화판): 몸통·표류는 소행성 그대로(자식 Hazard = HAZARD), 꼬리 = 중심에서 진행 반대 방향
## 선분 BodyClass.COMET_TAIL_LEN, 우주선 중심 거리 < COMET_TAIL_HALF면 StageBase._apply_hazards가 COMET.
## 꼬리 방향 = 이 프레임 속도(직선 표류 = drift_velocity, 궤도 = 접선)의 반대. 능력 무효 아이템이면 꼬리 없음(= 소행성).
## 시뮬 sim36 `comet` 항목과 같은 식.
## T161e 빨려 드는 혜성(hyper, 150 초강화판): 붕괴 블랙홀(hole_path) 중심 C로 휘는 나선. 씬 위치 = 출발점, u = (t + drift_phase) % drift_period / drift_period,
## r = r0(1 − u), θ = θ0 − spin·ln(1 − u). 꼬리 × COMET_HYPER_TAIL. r − 몸 ≤ 지평선이면 그 주기 동안 삼켜짐(StageBase._apply_collapse → collapse_update,
## 몸은 C에 숨김, 꼬리 없음). 블랙홀이 없으면 원본 혜성. 시뮬 sim44 comet hyper=True(comet_hyper).

const GROUP := "comet"

## T161e 빨려 드는 혜성.
@export var hyper := false
@export var hole_path: NodePath
## 나선 감김(+ = 각이 줄어드는 쪽, 화면에서 반시계). 반지름 속력과 접선 속력의 비.
@export var spin := 1.0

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
	if _hyper_live:
		return _hyper_tail
	var v := drift_velocity
	if use_orbit:
		var a := phase_rad + orbit_speed * _t
		v = Vector2(-sin(a), cos(a)) * signf(orbit_speed)
	return -v.normalized() if v.length() > 1e-6 else Vector2.LEFT


var _t := 0.0


var _hyper_live := false
var _hyper_tail := Vector2.LEFT
## 이번 프레임 r − 몸(삼킴 판정, StageBase가 지평선과 비교).
var hyper_reach := 1e18
var _dead := false


func _hole() -> Node2D:
	return get_node_or_null(hole_path) as Node2D if hyper and not hole_path.is_empty() else null


func sim_tick(t: float) -> void:
	_t = t
	var h := _hole()
	if h == null or drift_period <= 0.0:
		_hyper_live = false
		super.sim_tick(t)
		queue_redraw()
		return
	_hyper_live = true
	var c := h.global_position
	var rel := _base_pos - c
	var r0 := rel.length()
	var th0 := atan2(rel.y, rel.x)
	var u := fposmod(t + drift_phase, drift_period) / drift_period
	var r := r0 * (1.0 - u)
	var th := th0 - spin * log(1.0 - u)
	var ca := cos(th)
	var sa := sin(th)
	global_position = c + Vector2(ca, sa) * r
	var v := Vector2(-ca - spin * sa, -sa + spin * ca)
	_hyper_tail = -v.normalized()
	hyper_reach = r - BodyClass.COMET_HYPER_BODY
	queue_redraw()


## T161e: _apply_collapse가 update_state 뒤에 부름 — 이번 프레임 지평선 안이면 이 주기 동안 삼켜짐(몸은 중심에 숨김).
func collapse_update(h: Node) -> void:
	if not _hyper_live:
		return
	_dead = hyper_reach <= h.horizon
	if _dead:
		global_position = h.global_position
	visible = not _dead and not (h.has_method("shown_body") and hyper_reach <= h.shown_body())  # INBOX 12-28 02:40: 커진 몸 안이면 숨김(그림만, 판정은 지평선)


func tail_len() -> float:
	return BodyClass.COMET_TAIL_LEN * (BodyClass.COMET_HYPER_TAIL if hyper else 1.0)


## 우주선 중심이 꼬리 띠 안인가.
func tail_hits(pos: Vector2) -> bool:
	if not ability_on or _dead:
		return false
	var d := tail_dir()
	var rel := pos - global_position
	var along := clampf(rel.dot(d), 0.0, tail_len())
	return rel.distance_to(d * along) < BodyClass.COMET_TAIL_HALF


## 연출 시계(그리기 전용, 프레임 시간). 위치·판정은 sim_tick의 _t만 쓰므로 리플레이·시뮬 결정론과 무관.
var _fx_t := 0.0

const C_HOT := Color(0.94, 0.99, 1.0)
const C_TEAL := Color(0.45, 0.95, 1.0)
const C_COOL := Color(0.22, 0.30, 0.85)
const C_VIOLET := Color(0.45, 0.25, 0.80)
const SPARKS := 20
## 띠 점 수(머리 → 끝). 2026-12-20 성능: 36 → 20(꼭짓점 색이라 모양 차이 거의 없음).
const RIB_N := 20


func _process(delta: float) -> void:
	if not ability_on:
		return
	_fx_t += delta
	queue_redraw()


## 0~1 해시(상태 없는 입자용).
static func _h(x: float) -> float:
	return fposmod(sin(x * 12.9898 + 78.233) * 43758.5453, 1.0)


## T161e 빨려 드는 혜성 꼬리: 흰 주황 → 주황(ACC) → 적갈 → 검붉음.
const H_HOT := Color(1.0, 0.93, 0.8)
const H_TEAL := Color(1.0, 0.647, 0.314)
const H_COOL := Color(0.75, 0.28, 0.1)
const H_VIOLET := Color(0.4, 0.1, 0.06)


## 머리(0) → 끝(1) 식어 가는 색.
func _cool(k: float) -> Color:
	var a := H_HOT if hyper else C_HOT
	var b := H_TEAL if hyper else C_TEAL
	var c := H_COOL if hyper else C_COOL
	var d := H_VIOLET if hyper else C_VIOLET
	if k < 0.35:
		return a.lerp(b, k / 0.35)
	if k < 0.75:
		return b.lerp(c, (k - 0.35) / 0.4)
	return c.lerp(d, (k - 0.75) / 0.25)


## 이번 프레임 꼬리 전체(띠 넷 + 끝 캡 + 불티)를 모으는 버퍼 → canvas_item_add_triangle_array 한 번(2026-12-20 성능:
## draw_polygon·draw_circle을 수십 번 부르면 혜성 하나가 ~3ms였음).
var _pts := PackedVector2Array()
var _cols := PackedColorArray()
var _idx := PackedInt32Array()


## 띠 하나(머리 → 끝), 꼭짓점 색 삼각형 띠. mode: 0 먼지 꼬리 · 1 판정 띠 · 2 안쪽 불꽃 · 3 이온 심.
func _ribbon(mode: int, d: Vector2, nrm: Vector2, length: float, t: float, H: float) -> void:
	var m := RIB_N + 1
	var base := _pts.size()
	var top := PackedVector2Array()
	var bot := PackedVector2Array()
	var cl := PackedColorArray()
	for i in m:
		var k := float(i) / RIB_N
		var hw: float
		var off: float
		var col: Color
		match mode:
			0:
				hw = H * lerpf(0.7, 1.2, k) * (1.0 + 0.15 * sin(t * 5.0 + k * 11.0))
				off = 5.0 * k * k + 1.2 * k * sin(t * 3.1 + k * 7.0)
				col = Color(_cool(0.3 + 0.7 * k), 0.10 * (1.0 - k) * minf(1.0, k * 8.0))
			1:
				hw = H * (0.88 + 0.12 * sin(t * 9.0 - k * 14.0) * sin(t * 4.3 + k * 5.0))
				off = 0.0
				col = Color(_cool(0.35 + 0.65 * k), 0.20 - 0.11 * k)
			2:
				hw = H * lerpf(0.65, 0.25, k) * (0.75 + 0.25 * sin(t * 11.0 - k * 17.0))
				off = 1.5 * k * sin(t * 7.0 - k * 9.0)
				col = Color(_cool(k * 0.9), 0.38 * (1.0 - 0.75 * k))
			_:
				hw = lerpf(3.2, 0.8, k) * (0.8 + 0.2 * sin(t * 13.0 - k * 20.0))
				off = 1.5 * k * sin(t * 7.0 - k * 9.0)
				col = Color(_cool(k * 0.75), 0.95 - 0.6 * k)
		var c := d * (length * k) + nrm * off
		top.append(c + nrm * hw)
		bot.append(c - nrm * hw)
		cl.append(col)
	_pts.append_array(top)
	_pts.append_array(bot)
	_cols.append_array(cl)
	_cols.append_array(cl)
	for i in RIB_N:
		_idx.append_array([base + i, base + i + 1, base + m + i, base + i + 1, base + m + i + 1, base + m + i])


## 부채(가운데 c, 가장자리 점들) — 끝 캡·불티 원.
func _fan(c: Vector2, rim: PackedVector2Array, col: Color) -> void:
	var base := _pts.size()
	_pts.append(c)
	_cols.append(col)
	_pts.append_array(rim)
	for j in rim.size():
		_cols.append(col)
	for j in rim.size() - 1:
		_idx.append_array([base, base + 1 + j, base + 2 + j])


## 화면(카메라에 보이는 곳) 안에 꼬리가 조금이라도 있나. 밖이면 그리지 않는다(맵 밖에서 들어오는 흐름 혜성).
func _on_screen() -> bool:
	var vp := get_viewport()
	if vp == null:
		return true
	var view := vp.get_canvas_transform().affine_inverse() * vp.get_visible_rect()
	var r := tail_len() + 40.0
	return view.grow(r).has_point(global_position)


const SPARK_RIM := 7  # 불티 원 = 육각형(꼭짓점 7 = 닫힘)


## 꼬리(INBOX 2026-12-19): 먼지 꼬리(살짝 휜 옅은 띠) + 판정 띠(반폭 그대로, 가장자리 깜빡임) + 안쪽 불꽃 + 이온 심(가장 밝은 줄, 길이 140 끝까지)
## + 떨어져 나가는 불티 + 일렁이는 코마. `<filter>` 없이 반투명 폴리곤·원만. 무효면 아무것도 안 그림(= 소행성).
func _draw() -> void:
	if not ability_on or not _on_screen():
		return
	var d := tail_dir()
	var nrm := Vector2(-d.y, d.x)
	var L := tail_len()
	var H := BodyClass.COMET_TAIL_HALF
	var t := _fx_t
	_pts.clear()
	_cols.clear()
	_idx.clear()
	# 먼지 꼬리 — 끝으로 갈수록 한쪽으로 휨(끝 가로 이탈 ≤ 5px), 보라로 식음, 길이 깜빡임
	_ribbon(0, d, nrm, L * (0.9 + 0.05 * sin(t * 2.3)), t, H)
	# 판정 띠 — 반폭 H, 가장자리만 깜빡이고 끝(140)까지 남음
	_ribbon(1, d, nrm, L, t, H)
	# 판정 띠 끝 반원 캡(판정 = 캡슐) — 띠와 겹치지 않게 바깥 반원만
	var cap := PackedVector2Array()
	var rc := H * 0.88
	for j in 9:
		var ang := -PI / 2 + PI * float(j) / 8.0
		cap.append(d * L + (d * cos(ang) + nrm * sin(ang)) * rc)
	_fan(d * L, cap, Color(_cool(1.0), 0.09))
	# 안쪽 불꽃 — 혀처럼 날름거림
	_ribbon(2, d, nrm, L * (0.93 + 0.07 * sin(t * 6.3)), t, H)
	# 이온 심 — 가장 밝은 줄, 끝까지 보임
	_ribbon(3, d, nrm, L, t, H)
	# 불티: 머리에서 뒤로 흩어지며 식고 사라짐(작은 육각형)
	for i in SPARKS:
		var life := 0.9 + 0.5 * _h(float(i) * 3.7)
		var ph := t + float(i) * life / SPARKS * 2.3
		var cyc := floorf(ph / life)
		var a := fposmod(ph, life) / life
		var sd := float(i) * 17.3 + cyc * 5.1
		var reach := L * (0.55 + 0.4 * _h(sd))
		var side := (_h(sd + 1.0) * 2.0 - 1.0) * H * 0.8
		var p := d * (6.0 + reach * a) + nrm * (side * sqrt(a) + 1.5 * sin(t * 6.0 + float(i)))
		var rr := lerpf(3.4, 1.0, a) * (0.7 + 0.6 * _h(sd + 2.0))
		var rim := PackedVector2Array()
		for j in SPARK_RIM:
			rim.append(p + Vector2.from_angle(TAU * j / (SPARK_RIM - 1)) * rr)
		_fan(p, rim, Color(_cool(a * 0.95), 1.0 * (1.0 - a) * (0.6 + 0.4 * sin(t * 20.0 + float(i) * 2.0))))
	RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), _idx, _pts, _cols)
	# 코마: 머리 빛무리 일렁임
	var br := 1.0 + 0.08 * sin(t * 4.1) + 0.05 * sin(t * 9.7)
	var cm := H_TEAL if hyper else C_TEAL
	draw_circle(d * 3.0, 26.0 * br, Color(cm, 0.07))
	draw_circle(d * 2.0, 19.0 * br, Color(cm, 0.12))
	draw_circle(Vector2.ZERO, 14.0 * (2.0 - br), Color(H_HOT if hyper else C_HOT, 0.16))
