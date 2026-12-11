@tool
extends Node2D

## 적 포대(T110a, 단원 12 "포대의 선"). 레이저(kind LASER) 또는 추진 봉인탄(kind SHELL). 정해진 선(aim_deg)으로만 쏜다.
## T110b: 빙결탄(kind FREEZE, 적, 맞으면 FREEZE_F 멈춤)·아군 급유선(kind TANKER, 연료 캡슐, 몸체 충돌·아이템 대상 없음).
## 탄 셋(봉인·빙결·캡슐)은 같은 식(shell_dist/shell_hits), 종류마다 속도·맞음 반경만 다르다(sim29).
## 중력 없음. 수치 = BodyClass 포대 표, 시뮬 tools/stage_sim/sim28.py와 같은 식(프레임 정수 나이, 우주선 중심 판정).
## 판정은 StageBase가 부른다: 레이저 = _apply_hazards(적분 뒤) laser_hits, 봉인탄 = 프레임 시작 위치 shell_hits(TGF 자리),
## 몸체 = body_hits(선체 캡슐, 코로나와 같은 기하). 능력 무효(is_ability_object) = 쏘지 않음(몸체 충돌은 그대로).
## 피날레 진입 뒤에는 쏘지 않는다(StageBase가 finale_active면 부르지 않고, 그림도 멈춤).
## 그림: 몸체 SVG(자식 Body, aim_deg로 돎) + _draw(옅은 정해진 선 점선, 예고, 빔/탄). sim_tick(t)으로만 바뀐다.

enum Kind { LASER, SHELL, FREEZE, TANKER }
const GROUP := "turret"
const ITEM_GROUP := "item_target"
const C_LASER := Color(1.0, 0.3, 0.43)
const C_CORE := Color(1.0, 0.9, 0.92)
const C_SHELL := Color(0.35, 0.4, 0.5)
const C_RIM := Color(0.96, 0.97, 1.0)
const C_OFF := Color(0.6, 0.62, 0.7)
const C_ICE := Color(0.72, 0.92, 1.0)
const C_FUEL := Color(0.36, 0.95, 0.52)
const DASH := 8.0
const GAP := 7.0

@export var kind := Kind.LASER:
	set(value):
		kind = value
		queue_redraw()
## 쏘는 방향(도, 0 = 오른쪽, 90 = 아래). 노드 rotation은 쓰지 않는다.
@export var aim_deg := 0.0:
	set(value):
		aim_deg = value
		_orient()
		queue_redraw()
## 빔 끝 / 탄 사거리(포대 중심에서 px). 천체 앞에서 끊는다(빔·탄은 천체를 지나지 않게 배치).
@export var reach := 400.0:
	set(value):
		reach = value
		queue_redraw()
@export var period_frames := BodyClass.TURRET_PERIOD_F
@export var phase_seconds := 0.0

var ability_on := true:
	set(value):
		ability_on = value
		var b := get_node_or_null("Body") as CanvasItem
		if b:
			b.modulate = Color.WHITE if value else Color(0.6, 0.62, 0.7, 0.8)
		queue_redraw()

## ItemMark·HUD 클릭 크기.
var body_radius := BodyClass.TURRET_BODY
var _frame := 0
var _silent := false
## 우주선에 맞아 사라진 탄 번호(한 탄은 한 번만).
var _hit_shell := -1000000


func _ready() -> void:
	_orient()
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)
	if kind != Kind.TANKER:  # 아군 급유선은 아이템 대상이 아니다
		add_to_group(ITEM_GROUP)
	add_to_group("sim_mover")
	if kind != Kind.LASER and reach - BodyClass.TURRET_BODY >= shot_speed() * (period_frames - BodyClass.SHELL_WARN_F) / 60.0:
		push_warning("Turret %s: 탄 사거리가 길어 다음 탄 전에 안 사라짐(시뮬 sim29 assert)" % name)


func _orient() -> void:
	var b := get_node_or_null("Body") as Node2D
	if b:
		b.rotation = deg_to_rad(aim_deg)


func is_ability_object() -> bool:
	return kind != Kind.TANKER


func is_laser() -> bool:
	return kind == Kind.LASER


func is_shell() -> bool:
	return kind == Kind.SHELL


func is_freeze() -> bool:
	return kind == Kind.FREEZE


func is_tanker() -> bool:
	return kind == Kind.TANKER


## 탄을 쏘는 종류(봉인·빙결·캡슐).
func fires_shot() -> bool:
	return kind != Kind.LASER


func shot_speed() -> float:
	return BodyClass.CAPSULE_SPEED if kind == Kind.TANKER else BodyClass.SHELL_SPEED


func shot_hit() -> float:
	return BodyClass.CAPSULE_HIT if kind == Kind.TANKER else BodyClass.SHELL_HIT


func aim() -> Vector2:
	return Vector2.from_angle(deg_to_rad(aim_deg))


func _g(f: int) -> int:
	return f + roundi(phase_seconds * 60.0)


## 주기 안 나이(프레임).
func age(f: int) -> int:
	return posmod(_g(f), period_frames)


func laser_on(f: int) -> bool:
	var a := age(f)
	return kind == Kind.LASER and ability_on and a >= BodyClass.LASER_WARN_F and a < BodyClass.LASER_WARN_F + BodyClass.LASER_ON_F


## 켜진 빔 안인가(우주선 중심).
func laser_hits(world_pos: Vector2, f: int) -> bool:
	if not laser_on(f):
		return false
	var rel := world_pos - global_position
	var d := aim()
	var along := rel.dot(d)
	return along >= BodyClass.TURRET_BODY and along < reach and absf(d.x * rel.y - d.y * rel.x) < BodyClass.LASER_HALF_W


## 이 프레임 탄의 포대 중심 거리(살아 있지 않으면 −1). 맞아 사라진 탄도 −1.
func shell_dist(f: int) -> float:
	if kind == Kind.LASER or not ability_on:
		return -1.0
	var a := age(f) - BodyClass.SHELL_WARN_F
	if a < 0 or _g(f) / period_frames == _hit_shell:
		return -1.0
	var dd := BodyClass.TURRET_BODY + shot_speed() * a * (1.0 / 60.0)
	return dd if dd <= reach else -1.0


## 프레임 시작 위치가 탄에 닿았는가. 닿으면 그 탄은 사라진다(번호 기억).
func shell_hits(world_pos: Vector2, f: int) -> bool:
	var dd := shell_dist(f)
	if dd < 0.0:
		return false
	if world_pos.distance_to(global_position + aim() * dd) >= shot_hit():
		return false
	_hit_shell = _g(f) / period_frames
	return true


## 선체 캡슐 축과 포대 중심 거리 < 몸체 × HITBOX_SCALE + 선체 반지름(Sun.corona_hits와 같은 기하).
func body_hits(ship: Node2D) -> bool:
	if kind == Kind.TANKER:
		return false
	var dir := Vector2.from_angle(ship.rotation)
	var o := ship.global_position + dir * BodyClass.SHIP_HULL_OFFSET_X
	var half := BodyClass.SHIP_HULL_LENGTH * 0.5 - BodyClass.SHIP_HULL_RADIUS
	var t := clampf((global_position - o).dot(dir), -half, half)
	return global_position.distance_to(o + dir * t) < BodyClass.TURRET_BODY * BodyClass.HITBOX_SCALE + BodyClass.SHIP_HULL_RADIUS


func sim_tick(t: float) -> void:
	_frame = roundi(t * 60.0)
	var st := get_tree().get_first_node_in_group("stage")
	_silent = st != null and st.get("finale_active") == true
	queue_redraw()


func _draw() -> void:
	var d := aim()
	var n := Vector2(-d.y, d.x)
	var p0 := d * (BodyClass.TURRET_BODY + 2.0)
	var p1 := d * reach
	var col: Color = [C_LASER, C_RIM, C_ICE, C_FUEL][kind]
	var live := ability_on and not _silent
	# 정해진 선: 늘 보이는 옅은 점선 + 끝 눈금(준비 단계에서 길이 읽힌다).
	_dashed(p0, p1, Color(col if live else C_OFF, 0.22), 1.5)
	draw_line(p1 - n * 6.0, p1 + n * 6.0, Color(col if live else C_OFF, 0.35), 1.5, true)
	if not live:
		return
	var a := age(_frame)
	if kind == Kind.LASER:
		if a < BodyClass.LASER_WARN_F:  # 예고: 가는 조준선 깜빡임(끝으로 갈수록 빨라짐)
			var u := float(a) / BodyClass.LASER_WARN_F
			var blink := 0.5 + 0.5 * sin(a * (0.35 + 0.5 * u))
			draw_line(p0, p1, Color(C_LASER, 0.15 + 0.5 * blink * (0.4 + 0.6 * u)), 1.5, true)
			draw_circle(d * (BodyClass.TURRET_BODY + 4.0), 3.0 + 3.0 * u, Color(C_LASER, 0.25 + 0.4 * u))
		elif a < BodyClass.LASER_WARN_F + BodyClass.LASER_ON_F:  # 발사: 판정 폭(±10)을 바깥 띠로
			var k := a - BodyClass.LASER_WARN_F
			var fade := minf(1.0, minf(k + 1, BodyClass.LASER_ON_F - k) / 4.0)
			draw_line(p0, p1, Color(C_LASER, 0.18 * fade), BodyClass.LASER_HALF_W * 2.0, true)
			draw_line(p0, p1, Color(C_LASER, 0.55 * fade), 8.0, true)
			draw_line(p0, p1, Color(C_CORE, 0.95 * fade), 3.0, true)
			draw_circle(p0, 7.0, Color(C_LASER, 0.35 * fade))
			draw_circle(p0, 4.0, Color(C_CORE, 0.9 * fade))
			draw_circle(p1, 6.0, Color(C_LASER, 0.3 * fade))
	else:
		if a < BodyClass.SHELL_WARN_F:  # 예고: 포구 반짝임(종류 색 고리가 부풂)
			var u := float(a) / BodyClass.SHELL_WARN_F
			var m := d * (BodyClass.TURRET_BODY + 9.0)
			draw_circle(m, 3.0 + 5.0 * u, Color(col, 0.12 + 0.3 * u))
			draw_arc(m, 3.0 + 5.0 * u, 0.0, TAU, 24, Color(col, 0.4 + 0.5 * u), 1.5, true)
		var dd := shell_dist(_frame)
		if dd >= 0.0 and kind == Kind.FREEZE:
			_draw_crystal(d * dd, d)
		elif dd >= 0.0 and kind == Kind.TANKER:
			_draw_capsule(d * dd, d)
		elif dd >= 0.0:
			var c := d * dd
			for i in range(3, 0, -1):  # 꼬리
				draw_circle(c - d * (i * 7.0), 5.0 - i, Color(C_RIM, 0.08 * (4 - i)))
			draw_circle(c, 11.0, Color(C_RIM, 0.12))
			draw_circle(c, 7.0, C_SHELL)
			draw_arc(c, 7.0, 0.0, TAU, 24, C_RIM, 2.0, true)
			draw_circle(c, 2.0, C_RIM)


## 빙결탄: 흰-연청 육각 결정 + 꼬리(봉인탄과 같은 크기, 판정 14).
func _draw_crystal(c: Vector2, d: Vector2) -> void:
	for i in range(3, 0, -1):
		draw_circle(c - d * (i * 7.0), 5.0 - i, Color(C_ICE, 0.1 * (4 - i)))
	draw_circle(c, 12.0, Color(C_ICE, 0.14))
	var pts := PackedVector2Array()
	for i in 6:
		pts.append(c + Vector2.from_angle(i * TAU / 6.0 + _frame * 0.08) * 8.0)
	draw_colored_polygon(pts, Color(0.86, 0.96, 1.0))
	pts.append(pts[0])
	draw_polyline(pts, C_RIM, 1.5, true)
	for i in 3:
		var v := Vector2.from_angle(i * TAU / 6.0 + _frame * 0.08) * 6.0
		draw_line(c - v, c + v, Color(0.45, 0.7, 0.9, 0.8), 1.0, true)


## 연료 캡슐: 초록 알약(진행 방향으로 길쭉) + 흰 테 + 꼬리. 판정 24(잡기 쉬움)를 옅은 원으로.
func _draw_capsule(c: Vector2, d: Vector2) -> void:
	for i in range(3, 0, -1):
		draw_circle(c - d * (i * 8.0 + 4.0), 5.0 - i, Color(C_FUEL, 0.1 * (4 - i)))
	draw_circle(c, BodyClass.CAPSULE_HIT, Color(C_FUEL, 0.08))
	draw_arc(c, BodyClass.CAPSULE_HIT, 0.0, TAU, 32, Color(C_FUEL, 0.3), 1.0, true)
	var h := d * 5.0
	draw_line(c - h, c + h, C_RIM, 13.0, true)
	draw_circle(c - h, 6.5, C_RIM)
	draw_circle(c + h, 6.5, C_RIM)
	draw_line(c - h, c + h, C_FUEL, 10.0, true)
	draw_circle(c - h, 5.0, C_FUEL)
	draw_circle(c + h, 5.0, C_FUEL)
	draw_circle(c + h * 0.4, 2.2, Color(1, 1, 1, 0.9))


func _dashed(a: Vector2, b: Vector2, c: Color, w: float) -> void:
	var len := a.distance_to(b)
	if len <= 0.0:
		return
	var dir := (b - a) / len
	var s := 0.0
	while s < len:
		draw_line(a + dir * s, a + dir * minf(s + DASH, len), c, w, true)
		s += DASH + GAP
