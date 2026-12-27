@tool
extends Node2D

## 적 포대(T110a, 단원 12 "포대의 선"). 레이저(kind LASER) 또는 추진 봉인탄(kind SHELL). 정해진 선(aim_deg)으로만 쏜다.
## T110b: 빙결탄(kind FREEZE, 적, 맞으면 FREEZE_F 멈춤)·아군 급유선(kind TANKER, 연료 캡슐, 몸체 충돌·아이템 대상 없음).
## 탄 셋(봉인·빙결·캡슐)은 같은 식(shell_dist/shell_hits), 종류마다 속도·맞음 반경만 다르다(sim29).
## T118a: 중력건(kind GRAVGUN, 적): 같은 탄이 target 행성 표면(reach)에서 사라진 나이부터 GUN_F 동안 그 행성 중력 ×1.5/×0.5(gun_mult,
## StageBase 중력 합산에서 아이템과 곱). 우주선에 무해.
## T118b: 기믹 설치탄(kind DEPLOY, 적): 같은 탄이 reach(착탄 점)에서 사라진 나이부터 DEPLOY_F 동안 자식 "Payload"(WindBelt·GeoStorm·
## PlasmaStorm, 기존 기믹 그대로)를 켠다(deploy_on). Payload는 _enter_tree에서 착탄 점으로 옮기고, 스스로 부모 deploy_on을 보고 판정·그림을 켠다(sim31).
## T151a 강화판 H(strong): LASER = 연사 포대(20f × 3), GRAVGUN = 역중력건(× −0.8), FREEZE = 극저온탄(45f + 서리 영역 CryoFrost).
## 능력 무효면 강화판도 침묵(fires, INBOX 2026-12-22 09:20). 시뮬 sim41·sim42(off_full).
## T151b 강화판 I(strong): SHELL = 확산 봉인탄(burst_hits: 사거리 끝에서 반지름 BURST_R로 터짐, 잠김 BURST_LOCK_F),
## DEPLOY = 강화 설치탄(Payload가 강화판 기믹, 이 포대의 ability_on을 Payload가 따라감). 시뮬 sim42.
## 중력 없음. 수치 = BodyClass 포대 표, 시뮬 tools/stage_sim/sim28.py와 같은 식(프레임 정수 나이, 우주선 중심 판정).
## 판정은 StageBase가 부른다: 레이저 = _apply_hazards(적분 뒤) laser_hits, 봉인탄 = 프레임 시작 위치 shell_hits(TGF 자리),
## 몸체 = body_hits(선체 캡슐, 코로나와 같은 기하). 능력 무효(is_ability_object) = 쏘지 않음(몸체 충돌은 그대로).
## 피날레 진입 뒤에는 쏘지 않는다(StageBase가 finale_active면 부르지 않고, 그림도 멈춤).
## 그림: 몸체 SVG(자식 Body, aim_deg로 돎) + _draw(옅은 정해진 선 점선, 예고, 빔/탄). sim_tick(t)으로만 바뀐다.

enum Kind { LASER, SHELL, FREEZE, TANKER, GRAVGUN, DEPLOY }
const GROUP := "turret"
const ITEM_GROUP := "item_target"
const C_LASER := Color(1.0, 0.3, 0.43)
const C_CORE := Color(1.0, 0.9, 0.92)
const C_SHELL := Color(0.35, 0.4, 0.5)
const C_RIM := Color(0.96, 0.97, 1.0)
const C_OFF := Color(0.6, 0.62, 0.7)
const C_ICE := Color(0.72, 0.92, 1.0)
const C_FUEL := Color(0.36, 0.95, 0.52)
const C_GUN_UP := Color(1.0, 0.42, 0.36)
const C_GUN_DOWN := Color(0.4, 0.68, 1.0)
const C_DEPLOY := Color(1.0, 0.82, 0.25)
const C_RAPID := Color(0.86, 0.06, 0.24)
const C_GUN_REV := Color(0.5, 0.3, 1.0)
const C_CRYO := Color(0.1, 0.72, 0.88)
const C_BURST := Color(0.66, 0.3, 1.0)
const C_BURST_DARK := Color(0.2, 0.06, 0.34)
const C_DEPLOY_STRONG := Color(1.0, 0.5, 0.1)
const C_DEPLOY_DARK := Color(0.3, 0.13, 0.03)
const C_DARK := Color(0.1, 0.1, 0.1)
## 착탄 점 아이콘 원 반경(px).
const BADGE_R := 20.0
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
		_place_payload()
		queue_redraw()
## 빔 끝 / 탄 사거리(포대 중심에서 px). 천체 앞에서 끊는다(빔·탄은 천체를 지나지 않게 배치).
@export var reach := 400.0:
	set(value):
		reach = value
		_place_payload()
		queue_redraw()
@export var period_frames := BodyClass.TURRET_PERIOD_F
@export var phase_seconds := 0.0
## 중력건(T118a): true = 강화 ×1.5(빨강), false = 약화 ×0.5(파랑). target = 맞힐 행성(reach는 그 표면까지).
@export var gun_up := true:
	set(value):
		gun_up = value
		queue_redraw()
@export var target: NodePath
## 강화판 H·I(T151a·T151b): TANKER만 빼고 모두 뜻이 있다.
@export var strong := false:
	set(value):
		strong = value
		queue_redraw()

var ability_on := true:
	set(value):
		ability_on = value
		var b := get_node_or_null("Body") as CanvasItem
		if b:
			b.modulate = Color.WHITE if value else Color(0.6, 0.62, 0.7, 0.8)
		_pass_ability()
		queue_redraw()

## ItemMark·HUD 클릭 크기.
var body_radius := BodyClass.TURRET_BODY
var _frame := 0
var _silent := false
## 우주선에 맞아 사라진 탄 번호(한 탄은 한 번만).
var _hit_shell := -1000000
## 확산 봉인탄(그림용): 우주선에 직접 맞은 프레임·자리, 사거리 끝 터짐에 맞은 탄 번호(맞은 뒤에도 터짐 그림을 끝까지 그린다).
var _hit_frame := -1000000
var _hit_pos := Vector2.ZERO
var _burst_shell := -1000000


## T158d: 테서랙트 층 다시 시작(StageBase._reset_layer)에서 맞은 탄 기억을 지운다(시뮬 = 층마다 새 run).
## 안 지우면 frame 0으로 돌아간 다음 층에서 같은 번호 탄이 이미 맞은 것으로 남아 빙결·봉인이 안 걸린다.
func reset_hits() -> void:
	_hit_shell = -1000000
	_hit_frame = -1000000
	_hit_pos = Vector2.ZERO
	_burst_shell = -1000000
## 중력건: 탄이 사라지는(행성에 닿는) 주기 안 나이, 목표 노드.
var _gun_hit_age := 0
var _target: Node2D = null
var _target_pos := Vector2.ZERO  # T128b: 목표가 트리 밖(테서랙트 본 맵 1 윤곽)일 때 그림 자리
## 발사 주기 숫자(INBOX 2026-12-23 00:05): 내부 자식이 그리고, 값이 바뀔 때만 다시 그린다.
const CD_FONT := 11
const CD_GAP := 12.0
var _cd: Node2D = null
var _cd_key := []


## 설치탄: 자식 Payload를 착탄 점으로(자식 _ready 전 — PlasmaStorm이 _ready에서 자리를 기억한다).
func _enter_tree() -> void:
	_place_payload()


func _place_payload() -> void:
	var p := get_node_or_null("Payload") as Node2D
	if p and kind == Kind.DEPLOY:
		p.position = aim() * reach


## 강화 설치탄: 능력 무효를 설치물에 넘긴다(포대가 침묵하므로 설치물도 꺼짐). 원본 포대는 deploy_on이 꺼지므로 그대로 둔다.
func _pass_ability() -> void:
	if Engine.is_editor_hint() or kind != Kind.DEPLOY or not strong:
		return
	var p := get_node_or_null("Payload")
	if p:
		p.set("ability_on", ability_on)


func _ready() -> void:
	_orient()
	_cd = Node2D.new()
	_cd.name = "Countdown"
	_cd.draw.connect(_draw_countdown)
	add_child(_cd, false, Node.INTERNAL_MODE_FRONT)
	_gun_hit_age = gun_hit_age()
	_target = get_node_or_null(target) as Node2D
	if _target and _target.is_inside_tree():
		_target_pos = _target.global_position
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)
	if kind != Kind.TANKER:  # 아군 급유선은 아이템 대상이 아니다
		add_to_group(ITEM_GROUP)
	add_to_group("sim_mover")
	if kind != Kind.LASER and reach - BodyClass.TURRET_BODY >= shot_speed() * (period_frames - BodyClass.SHELL_WARN_F) / 60.0:
		push_warning("Turret %s: 탄 사거리가 길어 다음 탄 전에 안 사라짐(시뮬 sim29 assert)" % name)
	if kind == Kind.GRAVGUN and (period_frames < BodyClass.GUN_F or _target == null):
		push_warning("Turret %s: 중력건은 period ≥ GUN_F이고 target이 있어야 함(시뮬 sim30 assert)" % name)
	if kind == Kind.DEPLOY and (period_frames < BodyClass.DEPLOY_F or get_node_or_null("Payload") == null):
		push_warning("Turret %s: 설치탄은 period ≥ DEPLOY_F이고 자식 Payload가 있어야 함(시뮬 sim31 assert)" % name)
	if kind == Kind.SHELL and strong and period_frames < _gun_hit_age + BodyClass.BURST_F:
		push_warning("Turret %s: 확산 봉인탄은 다음 주기 전에 터짐이 끝나야 함(시뮬 sim42 assert)" % name)
	_pass_ability()


func _orient() -> void:
	var b := get_node_or_null("Body") as Node2D
	if b:
		b.rotation = deg_to_rad(aim_deg)


func is_ability_object() -> bool:
	return kind != Kind.TANKER


## 강화가 걸렸나(강화판 + 능력 무효 아님).
func strong_on() -> bool:
	return strong and ability_on


## 쏘는가: 능력 무효면 강화판도 침묵(INBOX 2026-12-22 09:20, 원본 포대와 같음).
func fires() -> bool:
	return ability_on


## 맞으면 멈추는 프레임 / 서리 영역을 남기는가(극저온탄).
func freeze_f() -> int:
	return BodyClass.CRYO_FREEZE_F if strong_on() else BodyClass.FREEZE_F


## 봉인탄에 맞으면 잠기는 프레임(확산 봉인탄은 터짐에 닿아도 같음).
func seal_f() -> int:
	return BodyClass.BURST_LOCK_F if strong_on() else BodyClass.SEAL_LOCK_F


func leaves_frost() -> bool:
	return kind == Kind.FREEZE and strong_on()


func is_laser() -> bool:
	return kind == Kind.LASER


func is_shell() -> bool:
	return kind == Kind.SHELL


func is_freeze() -> bool:
	return kind == Kind.FREEZE


func is_tanker() -> bool:
	return kind == Kind.TANKER


func is_gun() -> bool:
	return kind == Kind.GRAVGUN


## 설치탄 포대인가(Payload 자식이 _ready에서 부모를 알아볼 때 씀).
func is_deployer() -> bool:
	return kind == Kind.DEPLOY


## 설치된 기믹이 켜진 프레임인가: 능력 켬, 피날레 아님(지금 값), (나이 − 착탄 나이) % period < DEPLOY_F. 시뮬 sim31 ON[f].
func deploy_on(f: int) -> bool:
	if kind != Kind.DEPLOY or not fires():
		return false
	var st := get_tree().get_first_node_in_group("stage") if is_inside_tree() else null
	if st != null and st.get("finale_active") == true:
		return false
	return posmod(age(f) - _gun_hit_age, period_frames) < BodyClass.DEPLOY_F


## 남은 설치 프레임(꺼져 있으면 0, 그림용).
func deploy_left(f: int) -> int:
	if not deploy_on(f):
		return 0
	return BodyClass.DEPLOY_F - posmod(age(f) - _gun_hit_age, period_frames)


## 중력건 탄이 사라지는 주기 안 나이: SHELL_WARN_F + (shell_dist 식으로 reach를 넘는 첫 a). 시뮬 sim30 같은 식.
func gun_hit_age() -> int:
	var a := 0
	while BodyClass.TURRET_BODY + shot_speed() * a * (1.0 / 60.0) <= reach:
		a += 1
	return BodyClass.SHELL_WARN_F + a


## 중력건 효과가 켜진 프레임인가(능력 무효면 없음). 주기 그림과 같은 식이라 출발 전·프레임 0에도 이어진다.
func gun_active(f: int) -> bool:
	return kind == Kind.GRAVGUN and fires() and posmod(age(f) - _gun_hit_age, period_frames) < BodyClass.GUN_F


## 이 중력원에 거는 배율(목표가 아니거나 꺼져 있으면 1).
func gun_mult(g: Node, f: int) -> float:
	if g != _target or not gun_active(f):
		return 1.0
	if strong:
		return BodyClass.GUN_REVERSE if ability_on else BodyClass.GUN_DOWN
	return BodyClass.GUN_UP if gun_up else BodyClass.GUN_DOWN


## 남은 효과 프레임(꺼져 있으면 0, 그림용).
func gun_left(f: int) -> int:
	if not gun_active(f):
		return 0
	return BodyClass.GUN_F - posmod(age(f) - _gun_hit_age, period_frames)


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
	return kind == Kind.LASER and fires() and laser_k(age(f)) >= 0


## 나이 a가 켜진 발 안이면 그 발 안 프레임(0~), 아니면 −1. 원본 = 한 발 LASER_ON_F, 연사 = RAPID_ON_F × RAPID_SHOTS.
func laser_k(a: int) -> int:
	var k := a - BodyClass.LASER_WARN_F
	if k < 0:
		return -1
	if strong_on():
		var per := BodyClass.RAPID_ON_F + BodyClass.RAPID_GAP_F
		return k % per if k < per * BodyClass.RAPID_SHOTS and k % per < BodyClass.RAPID_ON_F else -1
	return k if k < BodyClass.LASER_ON_F else -1


## 한 발이 켜지는 나이인가(소리용).
func laser_starts(a: int) -> bool:
	return laser_k(a) == 0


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
	if kind == Kind.LASER or not fires():
		return -1.0
	var a := age(f) - BodyClass.SHELL_WARN_F
	if a < 0 or _g(f) / period_frames == _hit_shell:
		return -1.0
	var dd := BodyClass.TURRET_BODY + shot_speed() * a * (1.0 / 60.0)
	return dd if dd <= reach else -1.0


## 프레임 시작 위치가 탄에 닿았는가. 닿으면 그 탄은 사라진다(번호 기억).
func shell_hits(world_pos: Vector2, f: int) -> bool:
	if kind == Kind.GRAVGUN or kind == Kind.DEPLOY:  # 중력건·설치탄 탄은 우주선에 무해
		return false
	var dd := shell_dist(f)
	if dd < 0.0:
		return false
	if world_pos.distance_to(global_position + aim() * dd) >= shot_hit():
		return false
	_hit_shell = _g(f) / period_frames
	_hit_frame = f
	_hit_pos = world_pos
	return true


## 확산 봉인탄이 사거리 끝에서 터진 뒤 지난 프레임(0 ~ BURST_F − 1), 아니면 −1. 직접 맞아 사라진 탄은 여기서 안 터진다.
func burst_k(f: int) -> int:
	if kind != Kind.SHELL or not strong_on() or _g(f) / period_frames == _hit_shell:
		return -1
	var k := age(f) - _gun_hit_age
	return k if k >= 0 and k < BodyClass.BURST_F else -1


## 프레임 시작 위치가 터짐 안인가. 탄 하나에 한 번(번호 기억). 시뮬 sim42 같은 식.
func burst_hits(world_pos: Vector2, f: int) -> bool:
	if burst_k(f) < 0 or world_pos.distance_to(global_position + aim() * reach) >= BodyClass.BURST_R:
		return false
	_hit_shell = _g(f) / period_frames
	_burst_shell = _hit_shell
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


## 실제로 탄·빔이 나가는 주기 안 나이(레이저·연사 = 첫 발, 탄 종류 = 포구를 떠나는 때).
func fire_age() -> int:
	return BodyClass.LASER_WARN_F if kind == Kind.LASER else BodyClass.SHELL_WARN_F


## 다음 발사까지 남은 프레임(1..period). 발사 frame 바로 뒤부터 period가 다시 센다.
func frames_to_fire(f: int) -> int:
	return posmod(fire_age() - age(f) - 1, period_frames) + 1


## 숫자 값(숫자·색·자리·숨김)이 바뀌었을 때만 자식을 다시 그린다.
func _update_countdown() -> void:
	if _cd == null:
		return
	var vis := fires() and not _silent
	var rem := frames_to_fire(_frame)
	# 연사 포대는 그 자리에 남은 발 점 셋이 있어 한 줄 더 바깥(_draw_shots), 확산 봉인탄은 뒤 돌기만큼 바깥.
	var gap := CD_GAP
	if strong_on():
		gap += {Kind.LASER: 12.0, Kind.SHELL: 7.0}.get(kind, 0.0)
	var key := [vis, ceili(rem / 60.0), rem <= 60, aim_deg, kind, global_rotation, gap]
	if key == _cd_key:
		return
	_cd_key = key
	_cd.position = -aim() * (BodyClass.TURRET_BODY + gap)
	_cd.rotation = -global_rotation
	_cd.queue_redraw()


func _draw_countdown() -> void:
	if _cd_key.is_empty() or not _cd_key[0]:
		return
	var txt := str(_cd_key[1])
	var col := C_FUEL if kind == Kind.TANKER else (C_LASER if _cd_key[2] else C_RIM)
	var f := ThemeDB.fallback_font
	var sz := f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, CD_FONT)
	var o := Vector2(-sz.x * 0.5, f.get_ascent(CD_FONT) - sz.y * 0.5)
	_cd.draw_string_outline(f, o, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, CD_FONT, 3, Color(0, 0, 0, 0.7))
	_cd.draw_string(f, o, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, CD_FONT, Color(col, 0.95))


func _draw() -> void:
	_update_countdown()
	var d := aim()
	var n := Vector2(-d.y, d.x)
	var p0 := d * (BodyClass.TURRET_BODY + 2.0)
	var p1 := d * reach
	var col: Color = [C_LASER, C_RIM, C_ICE, C_FUEL, C_GUN_UP if gun_up and not strong else C_GUN_DOWN, C_DEPLOY][kind]
	if strong_on():
		col = {Kind.LASER: C_RAPID, Kind.GRAVGUN: C_GUN_REV, Kind.FREEZE: C_CRYO, Kind.SHELL: C_BURST, Kind.DEPLOY: C_DEPLOY_STRONG}.get(kind, col)
	var live := fires() and not _silent
	# 정해진 선: 늘 보이는 옅은 점선 + 끝 눈금(준비 단계에서 길이 읽힌다).
	_dashed(p0, p1, Color(col if live else C_OFF, 0.22), 1.5)
	draw_line(p1 - n * 6.0, p1 + n * 6.0, Color(col if live else C_OFF, 0.35), 1.5, true)
	if kind == Kind.DEPLOY:
		_draw_deploy_badge(p1, live)
	if not live:
		return
	var a := age(_frame)
	if kind == Kind.SHELL and strong_on():
		_draw_burst(p1, a)
	if kind == Kind.GRAVGUN:
		_draw_gun_effect(col)
		draw_circle(d * (BodyClass.TURRET_BODY - 3.0), 4.0, col)  # 포구 색(몸체 SVG는 봉인탄 것)
	if kind == Kind.LASER:
		if a < BodyClass.LASER_WARN_F:  # 예고: 가는 조준선 깜빡임(끝으로 갈수록 빨라짐)
			var u := float(a) / BodyClass.LASER_WARN_F
			var blink := 0.5 + 0.5 * sin(a * (0.35 + 0.5 * u))
			draw_line(p0, p1, Color(col, 0.15 + 0.5 * blink * (0.4 + 0.6 * u)), 1.5, true)
			draw_circle(d * (BodyClass.TURRET_BODY + 4.0), 3.0 + 3.0 * u, Color(col, 0.25 + 0.4 * u))
		elif laser_k(a) >= 0:  # 발사: 판정 폭(±10)을 바깥 띠로
			var k := laser_k(a)
			var on := BodyClass.RAPID_ON_F if strong_on() else BodyClass.LASER_ON_F
			var fade := minf(1.0, minf(k + 1, on - k) / 4.0)
			draw_line(p0, p1, Color(col, (0.34 if strong_on() else 0.18) * fade), BodyClass.LASER_HALF_W * 2.0, true)
			draw_line(p0, p1, Color(col, (0.85 if strong_on() else 0.55) * fade), 8.0, true)
			draw_line(p0, p1, Color(C_CORE, 0.95 * fade), 3.0, true)
			draw_circle(p0, 7.0, Color(col, 0.35 * fade))
			draw_circle(p0, 4.0, Color(C_CORE, 0.9 * fade))
			draw_circle(p1, 6.0, Color(col, 0.3 * fade))
		if strong_on():
			_draw_shots(a, col)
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
		elif dd >= 0.0 and kind == Kind.DEPLOY:
			_draw_deploy_shot(d * dd, d)
		elif dd >= 0.0 and kind == Kind.GRAVGUN:
			var c := d * dd
			for i in range(3, 0, -1):
				draw_circle(c - d * (i * 7.0), 5.0 - i, Color(col, 0.1 * (4 - i)))
			draw_circle(c, 11.0, Color(col, 0.16))
			draw_circle(c, 7.0, col)
			draw_arc(c, 7.0, 0.0, TAU, 24, C_RIM, 1.5, true)
			if strong_on():  # 역중력탄: 바깥 겹 + 바깥 화살표 둘
				draw_arc(c, 11.0, 0.0, TAU, 24, Color(col, 0.8), 1.5, true)
				_draw_out(c + n * 2.5, n, 3.0, Color(1, 1, 1, 0.95))
				_draw_out(c - n * 2.5, -n, 3.0, Color(1, 1, 1, 0.95))
			else:
				_draw_chevron(c, 3.5, Color(1, 1, 1, 0.95))
		elif dd >= 0.0:
			var c := d * dd
			if strong_on():  # 확산 봉인탄: 짙은 보라 탄 + 도는 돌기 넷
				for i in 4:
					var u := Vector2.from_angle(i * TAU / 4.0 + _frame * 0.1)
					_draw_out(c + u * 10.0, u, 4.5, col)
			for i in range(3, 0, -1):  # 꼬리
				draw_circle(c - d * (i * 7.0), 5.0 - i, Color(col, 0.08 * (4 - i)))
			draw_circle(c, 11.0, Color(col, 0.12))
			draw_circle(c, 7.0, C_BURST_DARK if strong_on() else C_SHELL)
			draw_arc(c, 7.0, 0.0, TAU, 24, col, 2.0, true)
			draw_circle(c, 2.0, C_RIM)


## 중력건 효과: 목표 행성 둘레 색 고리 + 남은 시간 호 + ▲(강화)/▼(약화) 셋. 스테이지 물리와 무관(보이기만).
func _draw_gun_effect(col: Color) -> void:
	if _target == null or not is_instance_valid(_target):
		return
	var left := gun_left(_frame) if not _silent else 0
	if left <= 0:
		return
	var c := to_local(_target.global_position if _target.is_inside_tree() else _target_pos)
	var br: float = _target.get("body_radius") if _target.get("body_radius") != null else 40.0
	var r := br + 12.0
	var fade := minf(1.0, (BodyClass.GUN_F - left + 1) / 8.0)
	draw_arc(c, r, 0.0, TAU, 64, Color(col, 0.28 * fade), 6.0, true)
	draw_arc(c, r, -PI / 2.0, -PI / 2.0 + TAU * left / BodyClass.GUN_F, 64, Color(col, 0.9 * fade), 2.5, true)
	if strong_on():  # 역중력: 링 화살표 여섯이 최종 부호 방향(밀면 바깥, 역중력 아이템과 겹쳐 당기면 안쪽)
		var st := get_tree().get_first_node_in_group("stage")
		var push: bool = st == null or not st.has_method("net_gravity_mult") or st.net_gravity_mult(_target) < 0.0
		draw_arc(c, r + 5.0, 0.0, TAU, 64, Color(col, 0.6 * fade), 1.5, true)
		for i in 6:
			var u := Vector2.from_angle(i * TAU / 6.0)
			var slide := fposmod(_frame * 0.25, 10.0)
			var q := c + u * (r + 16.0 + (slide if push else 10.0 - slide))
			var dir := u if push else -u
			var ac := Color(col.lightened(0.45), 0.95 * fade)
			draw_line(q - dir * 9.0, q, ac, 3.0, true)
			_draw_out(q + dir * 3.0, dir, 8.0, ac)
		return
	for i in 3:
		var p := c + Vector2.from_angle(-PI / 2.0 + i * TAU / 3.0 + PI / 3.0) * (r + 11.0)
		draw_circle(p, 7.0, Color(col, 0.85 * fade))
		_draw_chevron(p, 4.0, Color(1, 1, 1, fade))


## 확산 봉인탄: 터질 자리 점선 원(늘 보임, 탄이 다가올수록 진해짐) → 터지는 BURST_F 동안 판정 원판 + 퍼지는 고리(뒤 10f 사그라짐).
## 직접 맞은 탄은 맞은 자리에서 터진다(그림만, 이미 잠김).
func _draw_burst(end: Vector2, a: int) -> void:
	var id := _g(_frame) / period_frames
	var direct := id == _hit_shell and id != _burst_shell
	var u := 0.0
	if a < _gun_hit_age and not direct:
		u = clampf(float(a - BodyClass.SHELL_WARN_F) / maxi(1, _gun_hit_age - BodyClass.SHELL_WARN_F), 0.0, 1.0)
	draw_circle(end, BodyClass.BURST_R, Color(C_BURST, 0.03 + 0.07 * u))
	_dashed_circle(end, BodyClass.BURST_R, Color(C_BURST, 0.4 + 0.5 * u))
	var c := to_local(_hit_pos) if direct else end
	var k := _frame - _hit_frame if direct else a - _gun_hit_age
	const FADE := 10
	if k < 0 or k >= BodyClass.BURST_F + FADE:
		return
	var al := 1.0 if k < BodyClass.BURST_F else 1.0 - float(k - BodyClass.BURST_F + 1) / (FADE + 1)
	var g := 1.0 - pow(1.0 - minf(1.0, float(k + 1) / BodyClass.BURST_F), 2.0)
	draw_circle(c, BodyClass.BURST_R, Color(C_BURST, 0.26 * al))
	draw_arc(c, BodyClass.BURST_R, 0.0, TAU, 72, Color(C_BURST.lightened(0.45), 0.95 * al), 3.0, true)
	draw_arc(c, BodyClass.BURST_R * g, 0.0, TAU, 72, Color(C_BURST, 0.55 * al), 9.0, true)
	for i in 8:
		var v := Vector2.from_angle(i * TAU / 8.0)
		draw_line(c + v * BodyClass.BURST_R * g * 0.55, c + v * BodyClass.BURST_R * g * 0.9, Color(C_RIM, 0.7 * al), 2.0, true)


## 설치탄 착탄 점: 설치될 자리 점선 윤곽(꺼진 동안) + 아이콘 원(점선 원 + 기믹 아이콘) + 켜진 동안 줄어드는 노랑 테두리(남은 시간).
func _draw_deploy_badge(c: Vector2, live: bool) -> void:
	var p := get_node_or_null("Payload") as Node2D
	if p and Engine.is_editor_hint() and p.get_script() != null and not p.get_script().is_tool():
		p = null  # 에디터에서 @tool 아닌 설치물(폭풍)은 자리 표시 인스턴스라 메서드를 부를 수 없다(아이콘·윤곽 생략)
	var dk: String = p.deploy_kind() if p and p.has_method("deploy_kind") else ""
	var left := deploy_left(_frame) if live and not _silent else 0
	var cd := C_DEPLOY_STRONG if strong_on() else C_DEPLOY
	var base := cd if live else C_OFF
	if left <= 0 and p:  # 생길 자리: 기믹 윤곽 점선(옅게)
		var oc := Color(base, 0.5 if strong_on() else 0.3)
		if dk == "wind":
			var sz: Vector2 = p.get("size")
			var corners := [Vector2(-sz.x, -sz.y), Vector2(sz.x, -sz.y), Vector2(sz.x, sz.y), Vector2(-sz.x, sz.y)]
			for i in 4:
				_dashed(c + (corners[i] * 0.5).rotated(p.rotation), c + (corners[(i + 1) % 4] * 0.5).rotated(p.rotation), oc, 1.5)
		else:
			_dashed_circle(c, _payload_r(p), oc)
			if strong_on() and p.has_method("tail_outline"):  # 자기꼬리 영역: 꼬리 윤곽도
				var tp: PackedVector2Array = p.tail_outline()
				for i in range(0, tp.size() - 1, 2):
					draw_line(c + tp[i], c + tp[i + 1], oc, 1.5, true)
			if strong_on() and p.has_method("ring_radius"):  # 허리케인: 바깥 회전 고리도
				_dashed_circle(c, p.ring_radius(), oc)
	# 아이콘 원: 어두운 바탕 + 점선 테 + 아이콘
	draw_circle(c, BADGE_R, Color(0.05, 0.06, 0.1, 0.7))
	_dashed_circle(c, BADGE_R, Color(base, 0.85 if live else 0.5))
	_draw_dep_icon(c, dk, p, live)
	if live and strong_on():
		_draw_strong_mark(c)
	if left > 0:  # 남은 시간: 줄어드는 테두리 + 끝나기 30f 전 깜빡. 둥근 기믹(폭풍·자기장)은 몸이 아이콘을 덮으므로 기믹 바깥에 두른다.
		var blink := 1.0 if left > 30 else 0.45 + 0.55 * absf(sin(left * 0.35))
		var rr := BADGE_R + 4.0
		if p and dk != "wind":
			rr = _payload_r(p) + 14.0
		draw_arc(c, rr, 0.0, TAU, 64, Color(cd, 0.18 * blink), 4.0, true)
		draw_arc(c, rr, -PI / 2.0, -PI / 2.0 + TAU * left / BodyClass.DEPLOY_F, 64, Color(cd, 0.95 * blink), 4.0, true)


## 설치될 기믹의 지금 몸 반경(허리케인은 × HURR_SCALE, 무효면 원본).
func _payload_r(p: Node2D) -> float:
	return p.hazard_radius() if p.has_method("hazard_radius") else float(p.get("radius"))


## 강화 표시: 아이콘 원 위쪽의 겹친 위 화살촉 둘(짙은 바탕).
func _draw_strong_mark(c: Vector2) -> void:
	var m := c + Vector2(0, -BADGE_R)
	draw_circle(m, 8.5, C_DEPLOY_DARK)
	draw_arc(m, 8.5, 0.0, TAU, 24, C_DEPLOY_STRONG, 1.5, true)
	for i in 2:
		var y := -1.0 + i * 4.0
		draw_polyline(PackedVector2Array([m + Vector2(-4.0, y + 1.5), m + Vector2(0, y - 2.5), m + Vector2(4.0, y + 1.5)]), Color(1, 0.95, 0.85), 1.8, true)


## 설치될 기믹 아이콘(코드 그림): 자기장 = 도는 화살 호(초록 시계/보라 반시계), 바람 = 바람 방향 화살촉 셋, 폭풍 = 분홍 소용돌이.
func _draw_dep_icon(c: Vector2, dk: String, p: Node2D, live: bool) -> void:
	var a := 0.95 if live else 0.5
	if dk == "mag":
		var sp: int = p.get("steady_spin") if p.get("steady_spin") != 0 else 1
		var col := Color(Color(0.3, 1.0, 0.53) if sp > 0 else Color(0.71, 0.48, 1.0), a)
		var r := 10.0
		var a0 := -PI * 0.75
		var a1 := a0 + PI * 1.5 * sp
		draw_arc(c, r, minf(a0, a1), maxf(a0, a1), 24, col, 2.5, true)
		var tip := c + Vector2.from_angle(a1) * r
		var tg := Vector2.from_angle(a1 + PI / 2.0 * sp)
		var nr := Vector2.from_angle(a1)
		draw_colored_polygon(PackedVector2Array([tip + tg * 5.0, tip - nr * 4.5, tip + nr * 4.5]), col)
	elif dk == "wind":
		var dir := Vector2.from_angle(p.rotation)
		var n := Vector2(-dir.y, dir.x)
		for i in 3:
			var q := c + dir * (i - 1) * 6.0
			draw_polyline(PackedVector2Array([q - dir * 4.0 + n * 6.0, q + dir * 3.0, q - dir * 4.0 - n * 6.0]), Color(0.5, 1.0, 0.66, a), 2.2, true)
	elif dk == "storm":
		var col := Color(1.0, 0.44, 0.85, a)
		for i in 3:
			var r := 4.0 + i * 3.5
			var s := i * 2.1 - _frame * 0.04
			draw_arc(c, r, s, s + PI * 1.2, 16, col, 2.0, true)


## 설치탄 탄: 노랑 탄 + 검정 "!" + 꼬리.
func _draw_deploy_shot(c: Vector2, d: Vector2) -> void:
	if strong_on():  # 강화: 어두운 탄 + 주황 테 두 겹 + 흰 "!"
		for i in range(3, 0, -1):
			draw_circle(c - d * (i * 7.0), 5.0 - i, Color(C_DEPLOY_STRONG, 0.16 * (4 - i)))
		draw_circle(c, 9.0, C_DEPLOY_DARK)
		draw_arc(c, 9.0, 0.0, TAU, 24, C_DEPLOY_STRONG, 2.0, true)
		draw_arc(c, 13.0, 0.0, TAU, 24, Color(C_DEPLOY_STRONG, 0.7), 1.5, true)
		draw_line(c + Vector2(0, -4.5), c + Vector2(0, 1.0), C_RIM, 2.2, true)
		draw_circle(c + Vector2(0, 3.6), 1.2, C_RIM)
		return
	for i in range(3, 0, -1):
		draw_circle(c - d * (i * 7.0), 5.0 - i, Color(C_DEPLOY, 0.12 * (4 - i)))
	draw_circle(c, 12.0, Color(C_DEPLOY, 0.16))
	draw_circle(c, 8.0, C_DEPLOY)
	draw_arc(c, 8.0, 0.0, TAU, 24, Color(1, 0.97, 0.85), 1.5, true)
	draw_line(c + Vector2(0, -4.5), c + Vector2(0, 1.0), C_DARK, 2.2, true)
	draw_circle(c + Vector2(0, 3.6), 1.2, C_DARK)


func _dashed_circle(c: Vector2, r: float, col: Color) -> void:
	var n := maxi(12, int(TAU * r / (DASH + GAP)))
	for i in n:
		var a0 := i * TAU / n
		draw_arc(c, r, a0, a0 + TAU / n * DASH / (DASH + GAP), 4, col, 1.5, true)


## 연사 포대 남은 발수: 몸체 뒤쪽 눈금 셋(남은 발 = 채움, 쏜 발 = 빈 칸). 다음 주기에 다시 셋.
func _draw_shots(a: int, col: Color) -> void:
	var d := aim()
	var n := Vector2(-d.y, d.x)
	var per := BodyClass.RAPID_ON_F + BodyClass.RAPID_GAP_F
	var spent := 0 if a < BodyClass.LASER_WARN_F else mini(BodyClass.RAPID_SHOTS, floori(float(a - BodyClass.LASER_WARN_F) / per) + 1)
	for i in BodyClass.RAPID_SHOTS:
		var p := -d * (BodyClass.TURRET_BODY + 9.0) + n * (i - 1) * 9.0
		if i >= spent:
			draw_circle(p, 3.2, col.lightened(0.25))
		draw_arc(p, 3.2, 0.0, TAU, 16, Color(C_RIM, 0.85 if i >= spent else 0.35), 1.2, true)


## u 방향을 가리키는 화살촉.
func _draw_out(p: Vector2, u: Vector2, s: float, col: Color) -> void:
	var w := Vector2(-u.y, u.x)
	draw_colored_polygon(PackedVector2Array([p + u * s, p - u * s * 0.6 + w * s * 0.65, p - u * s * 0.6 - w * s * 0.65]), col)


## ▲(강화) 또는 ▼(약화) 작은 삼각형.
func _draw_chevron(c: Vector2, s: float, col: Color) -> void:
	var k := -1.0 if gun_up and not strong else 1.0
	draw_colored_polygon(PackedVector2Array([c + Vector2(0, k * s), c + Vector2(-s, -k * s * 0.7), c + Vector2(s, -k * s * 0.7)]), col)


## 빙결탄: 흰-연청 육각 결정 + 꼬리(봉인탄과 같은 크기, 판정 14).
func _draw_crystal(c: Vector2, d: Vector2) -> void:
	var cryo := strong_on()
	var col := C_CRYO if cryo else C_ICE
	if cryo:  # 극저온탄: 바깥 결정 가시 여섯(짙은 시안)
		for i in 6:
			var u := Vector2.from_angle((i + 0.5) * TAU / 6.0 + _frame * 0.08)
			_draw_out(c + u * 8.0, u, 5.0, col)
	for i in range(3, 0, -1):
		draw_circle(c - d * (i * 7.0), 5.0 - i, Color(col, 0.1 * (4 - i)))
	draw_circle(c, 12.0, Color(col, 0.14))
	var pts := PackedVector2Array()
	for i in 6:
		pts.append(c + Vector2.from_angle(i * TAU / 6.0 + _frame * 0.08) * 8.0)
	draw_colored_polygon(pts, Color(0.04, 0.42, 0.6) if cryo else Color(0.86, 0.96, 1.0))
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
