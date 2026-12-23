@tool
extends Node2D

## 구조 캡슐(T118a, 단원 14 "구조 신호", 아군·선택). 안의 생명체가 보이는 캡슐이 정해진 직선으로 느리게 표류한다(중력 아님).
## 자리 = 시작 자리 + 방향 × drift_speed × frame/60 (sim_tick, 출발 전에도 표류). drift_len을 다 가면 잃음(행성에 닿음 — 배치에서 끝 = 행성 표면).
## 잡기·끌기는 StageBase(_apply_rescue)가 판정한다: 프레임 시작 위치와 중심 거리 < RESCUE_HIT면 끌기 시작(추진 × RESCUE_THRUST).
## 끄는 동안은 follow(ship)로 우주선 뒤 RESCUE_TOW에 매달린다(보이기만). 시뮬 tools/stage_sim/sim30.py와 같은 식.
## 창 안 생명체(Body/Creature) = 구조 도감 표(core/Rescues.gd)에서 이 스테이지의 줄 — 표에 없는 씬(테스트)은 첫 줄.
## 그림: 몸체 SVG(자식 Body) + _draw(표류 길 점선·끝 ×, "!" 말풍선, 끄는 줄). 충돌·중력·아이템 없음.
## 테서랙트 칸(사람 2026-12-23, Stage 83·88): 별처럼 본 맵 1·방에서는 시작 자리에 주황 점선 윤곽 + 캡슐·"!" 표식만(잡을 수 없음),
## 본 맵 2로 넘어가면 "테서랙트가 만든 캡슐"(주황 + 빛 줄 격자 테)이 커지며 나타나 표류를 시작한다(본 맵 2 frame 0부터).
## 전에는 본 맵 1에서 끌고 들어가도 본 맵 2에서 풀려 다시 나타났다.

const Rescues := preload("res://scenes/core/Rescues.gd")
const GROUP := "rescue_capsule"
const C_LINE := Color(0.55, 1.0, 0.7)
const C_BUBBLE := Color(1.0, 0.95, 0.75)
const C_TESS := Color(1.0, 0.66, 0.30, 0.8)  # StarPickup.C_TESS와 같은 색
const APPEAR_S := 0.4  # StarPickup.APPEAR_S와 같음

@export var drift_deg := 90.0:
	set(value):
		drift_deg = value
		queue_redraw()
@export var drift_speed := BodyClass.RESCUE_DRIFT
@export var drift_len := 200.0:
	set(value):
		drift_len = value
		queue_redraw()

var towed := false
var _origin := Vector2.ZERO
var _frame := 0
var _ship: Node2D = null
var _lost_frame := -1
var _tess_wait := false  # true = 테서랙트 칸의 본 맵 1·방: 윤곽만, 잡을 수 없음
var _appearing := false


func _ready() -> void:
	_origin = position
	var sid = get_parent().get("stage_id")
	var art := get_node_or_null("Body/Creature") as Sprite2D  # 에디터가 옛 프리팹을 들고 있으면 없을 수 있다
	if art:
		art.texture = Rescues.texture(maxi(Rescues.index_of(sid if sid is String else ""), 0))
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)
	add_to_group("sim_mover")
	_hook_tesseract.call_deferred()


## 스테이지 _ready 뒤에 본다(StarPickup과 같은 방식).
func _hook_tesseract() -> void:
	var stage := get_tree().get_first_node_in_group("stage")
	if stage == null or not stage.has_method("has_tesseract") or not stage.has_tesseract():
		return
	if stage.tess_phase == stage.Tess.MAIN2:  # 포인트 강제로 바로 본 맵 2: 나타남 연출 없이
		_orange_look()
		return
	_tess_wait = true
	_set_body_visible(false)
	queue_redraw()
	stage.tess_phase_changed.connect(_on_tess_phase)


func _on_tess_phase(phase: int) -> void:
	var stage := get_tree().get_first_node_in_group("stage")
	if stage == null or phase != stage.Tess.MAIN2 or not _tess_wait:
		return
	_tess_wait = false
	_appearing = true
	_lost_frame = -1
	_set_body_visible(true)
	_orange_look()
	queue_redraw()


func _set_body_visible(v: bool) -> void:
	var b := get_node_or_null("Body") as Node2D
	if b:
		b.visible = v
		if not v:
			b.scale = Vector2.ZERO


## StarPickup._orange_look과 같은 그림(주황 modulate + orange_veil).
func _orange_look() -> void:
	var b := get_node_or_null("Body") as Node2D
	if b == null or b.has_node("OrangeVeil"):
		return
	modulate = Color(1.0, 0.72, 0.42)
	var veil := Sprite2D.new()
	veil.name = "OrangeVeil"
	veil.texture = preload("res://assets/svg/effects/orange_veil.svg")
	veil.scale = Vector2.ONE * ((BodyClass.RESCUE_HIT + 6.0) / 56.0)
	veil.z_index = 1
	b.add_child(veil)


func dir() -> Vector2:
	return Vector2.from_angle(deg_to_rad(drift_deg))


func drift_at(f: int) -> float:
	return drift_speed * f * (1.0 / 60.0)


## 프레임 f에 아직 표류 중인가(잃지 않았고 끌려가지 않음).
func alive(f: int) -> bool:
	return not _tess_wait and not towed and drift_at(f) < drift_len


## 프레임 f의 자리(부모 좌표 = 스테이지 좌표, 스테이지 직속 자식으로 둔다).
func pos_at(f: int) -> Vector2:
	return _origin + dir() * drift_at(f)


## 프레임 시작 위치가 캡슐에 닿았는가(StageBase가 부른다, 끌기 시작은 StageBase).
func pick_hits(world_pos: Vector2, f: int) -> bool:
	return alive(f) and world_pos.distance_to(get_parent().to_global(pos_at(f))) < BodyClass.RESCUE_HIT


func start_tow(ship: Node2D) -> void:
	towed = true
	_ship = ship
	follow()


## 우주선 뒤 RESCUE_TOW에 매달림(StageBase가 물리 프레임 끝에 부른다).
func follow() -> void:
	if _ship == null:
		return
	var back := Vector2.from_angle(_ship.rotation)
	global_position = _ship.global_position - back * BodyClass.RESCUE_TOW
	queue_redraw()


func sim_tick(t: float) -> void:
	_frame = roundi(t * 60.0)
	if towed:
		return
	if _tess_wait:
		position = _origin
		queue_redraw()
		return
	if drift_at(_frame) < drift_len:
		position = pos_at(_frame)
		visible = true
		var bb := get_node_or_null("Body") as Node2D
		if bb:
			if _appearing:
				var k := clampf(t / APPEAR_S, 0.0, 1.0)
				if k >= 1.0:
					_appearing = false
				bb.scale = Vector2.ONE * (1.0 - pow(1.0 - k, 3.0))  # ease-out
			else:
				bb.scale = Vector2.ONE
	else:
		if _lost_frame < 0:
			_lost_frame = _frame
		position = _origin + dir() * drift_len
		visible = _frame - _lost_frame < 20  # 잃는 순간: 20프레임 동안 작아지며 사라짐
		var b := get_node_or_null("Body") as Node2D
		if b:
			b.scale = Vector2.ONE * maxf(0.05, 1.0 - (_frame - _lost_frame) / 20.0)
	queue_redraw()


func _draw() -> void:
	if _tess_wait:
		# "여기에 캡슐이 생긴다": 시작 자리에 주황 점선 원 + 옅은 채움(StarPickup 윤곽과 같은 색).
		draw_circle(Vector2.ZERO, 14.0, Color(C_TESS, 0.10))
		var n := 20
		for i in n:
			if i % 2 == 0:
				draw_arc(Vector2.ZERO, 14.0, TAU * i / n, TAU * (i + 1) / n, 4, C_TESS, 2.0, true)
		# 표식(사람 2026-12-23): 캡슐 창(안쪽 원) + 위 손잡이 + 오른쪽 위 "!" 말풍선 윤곽 — 진짜 캡슐 그림과 같은 자리.
		draw_arc(Vector2.ZERO, 6.5, 0.0, TAU, 20, C_TESS, 1.5, true)
		draw_line(Vector2(0, -14), Vector2(0, -18), C_TESS, 2.0, true)
		var bc := Vector2(17, -24)
		draw_arc(bc, 9.0, 0.0, TAU, 24, C_TESS, 1.5, true)
		draw_polyline(PackedVector2Array([bc + Vector2(-4, 8), bc + Vector2(-9, 14), bc + Vector2(-1, 8.6)]), C_TESS, 1.5, true)
		draw_line(bc + Vector2(0, -5), bc + Vector2(0, 1.5), C_TESS, 2.5, true)
		draw_circle(bc + Vector2(0, 4.8), 1.5, C_TESS)
		return
	var d := dir()
	if towed:
		if _ship != null:  # 끄는 줄: 캡슐 → 우주선 꼬리
			var to := to_local(_ship.global_position - Vector2.from_angle(_ship.rotation) * 22.0)
			draw_line(Vector2.ZERO, to, Color(C_LINE, 0.7), 1.5, true)
			draw_circle(Vector2.ZERO, 13.0, Color(C_LINE, 0.12))
		return
	var lost := drift_at(_frame) >= drift_len if not Engine.is_editor_hint() else false
	if lost:
		return
	# 남은 표류 길(옅은 점선) + 끝 × (잃는 자리).
	var here := Vector2.ZERO
	var o := position if Engine.is_editor_hint() else _origin
	var end := (o + d * drift_len) - position
	var len := here.distance_to(end)
	var s := 16.0
	while s < len:
		draw_line(d * s, d * minf(s + 6.0, len), Color(C_LINE, 0.28), 1.5, true)
		s += 13.0
	var n := Vector2(-d.y, d.x)
	draw_line(end - (d + n) * 5.0, end + (d + n) * 5.0, Color(1.0, 0.45, 0.4, 0.6), 2.0, true)
	draw_line(end - (d - n) * 5.0, end + (d - n) * 5.0, Color(1.0, 0.45, 0.4, 0.6), 2.0, true)
	# 잡는 범위(옅은 원).
	draw_arc(Vector2.ZERO, BodyClass.RESCUE_HIT, 0.0, TAU, 32, Color(C_LINE, 0.25), 1.0, true)
	# "!" 말풍선(글자 없음, 도형): 오른쪽 위, 깜빡임은 frame 기준.
	var bc := Vector2(17, -24)
	var k := 0.75 + 0.25 * sin(_frame * 0.15)
	draw_colored_polygon(PackedVector2Array([bc + Vector2(-5, 8), bc + Vector2(1, 8), bc + Vector2(-9, 15)]), Color(C_BUBBLE, 0.9 * k))
	draw_circle(bc, 10.0, Color(C_BUBBLE, 0.9 * k))
	draw_line(bc + Vector2(0, -6), bc + Vector2(0, 2), Color(0.85, 0.2, 0.15), 3.0, true)
	draw_circle(bc + Vector2(0, 5.5), 1.7, Color(0.85, 0.2, 0.15))
