@tool
extends Node2D

## 지자기 폭풍 + 오로라(T65, 단원 7). 중력·충돌 없음. 우주선 중심이 radius 안이면 자기장 행성(T42)과 같이 속도를
## spin × BodyClass.MAG_TURN × DT 돌린다(StageBase._apply_abilities, 시뮬 sim16 `geo`). 회전 방향은 flip_seconds마다 뒤집힌다:
## spin_at(frame) = +1(화면 시계) if posmod(frame + phase, 2h) < h else −1 (h = flip 프레임, 펄서처럼 프레임 정수).
## 커튼 색 = 지금 방향(초록 시계 · 보라 반시계), 림 화살촉 = 도는 방향, 위쪽 점 개수·번쩍임 = 다음 뒤집힘까지 남은 초.
## decor = true면 물리 없는 오로라 띠 장식(decor_size 사각형, 판정·그룹·아이템 대상 없음).
## ability_on=false(능력 무효 아이템)면 휘지 않고 커튼이 회색으로 옅어진다. 모든 연출은 sim_tick(t)으로만.

## T118b: 기믹 설치탄 포대(Turret kind DEPLOY)의 자식 "Payload"면 부모 deploy_on(frame)이 참인 동안만 판정·그림이 켜지고, 아이템 대상이 아니다.
## 설치된 자기장 영역은 steady_spin(±1)으로 방향을 고정한다(남은 초 점 없음, 시뮬 sim31 'mag').

## T141b 강화판 D: strong = 캐링턴 폭풍 — 반주기 프레임 ÷ CARRINGTON_DIV(반올림, 위상 그대로), 도는 세기 × CARRINGTON_TURN,
## 커튼 아래가 붉게 물듦(코드 그림). 능력 무효면 원본 지자기 폭풍(박자·세기·색)으로 내려갈 뿐 영역은 남는다. 시뮬 sim37 geo strong.

const GROUP := "geo_storm"
const ITEM_GROUP := "item_target"
const C_CW := Color(0.30, 1.0, 0.53)    # #4DFF88 초록 = 시계
const C_CCW := Color(0.71, 0.48, 1.0)   # #B57BFF 보라 = 반시계
const C_OFF := Color(0.6, 0.64, 0.7)
const STRIPE_GAP := 8.0
const STRIPE_W := 18.0  # 간격보다 넓게 겹쳐 줄이 부드럽게 섞인다(바코드처럼 안 보이게)
const CHEVRONS := 6
const FLICKER_FRAMES := 45
const C_RED := Color(1.0, 0.25, 0.3)  # T141b 캐링턴: 붉은 오로라(커튼 아랫단·림 바깥 겹)

## 영역 반경(px). 통과 시간이 반주기보다 짧게 작게 둔다(아이디어 5절).
@export var radius := 100.0:
	set(value):
		radius = value
		body_radius = value
		queue_redraw()
## 반주기(초): 이만큼마다 방향이 뒤집힌다.
@export var flip_seconds := 3.0
## 시작 위상(초). frame 0이 주기의 어디인지(0 = 시계 반주기의 시작).
@export var phase_seconds := 0.0
## 물리 없는 오로라 장식.
@export var decor := false
## 0 = 주기로 뒤집힘(평소), +1/−1 = 늘 시계/반시계(설치탄 자기장 영역, T118b).
@export var steady_spin := 0
@export var decor_size := Vector2(420, 150)
## T141b: 캐링턴 폭풍(강화판). 프리팹 GeoStorm_Carrington.
@export var strong := false:
	set(value):
		strong = value
		queue_redraw()

var ability_on := true:
	set(value):
		ability_on = value
		queue_redraw()
## ItemMark·HUD 클릭 크기(중력원의 body_radius와 같은 자리).
var body_radius := 100.0
var _t := 0.0
var _f := 0
## 설치탄 포대(부모, T118b). null이면 늘 켜진 평소 영역.
var _dep: Node = null


func _ready() -> void:
	body_radius = radius
	if Engine.is_editor_hint():
		return
	add_to_group("sim_mover")
	var par := get_parent()
	if par != null and par.has_method("is_deployer") and par.is_deployer():
		_dep = par
	if not decor:
		add_to_group(GROUP)
		if _dep == null:
			add_to_group(ITEM_GROUP)


func deploy_kind() -> String:
	return "mag"


static func frames_of(seconds: float) -> int:
	return int(round(seconds * 60.0))


func is_ability_object() -> bool:
	return not decor


## 캐링턴이 지금 걸려 있는가(강화판 + 능력 무효 아님).
func strong_active() -> bool:
	return strong and ability_on


## 반주기 프레임: 원본 frames_of(flip_seconds), 캐링턴 ÷ CARRINGTON_DIV(반올림).
func half_frames() -> int:
	var h := frames_of(flip_seconds)
	if strong_active():
		h = roundi(h / BodyClass.CARRINGTON_DIV)
	return maxi(1, h)


## 도는 세기 배율(× MAG_TURN): 원본 1, 캐링턴 CARRINGTON_TURN.
func turn_mult() -> float:
	return BodyClass.CARRINGTON_TURN if strong_active() else 1.0


## frame에서의 회전 방향: +1 = 화면 시계(초록), −1 = 반시계(보라).
func spin_at(frame: int) -> int:
	if steady_spin != 0:
		return 1 if steady_spin > 0 else -1
	var h := half_frames()
	return 1 if posmod(frame + frames_of(phase_seconds), 2 * h) < h else -1


## frame에서 다음 뒤집힘까지 남은 프레임(1..h).
func frames_to_flip(frame: int) -> int:
	var h := half_frames()
	return h - posmod(frame + frames_of(phase_seconds), h)


func in_zone(world_pos: Vector2) -> bool:
	if _dep != null and not _dep.deploy_on(_f):
		return false
	return (ability_on or strong) and not decor and world_pos.distance_to(global_position) < radius


func sim_tick(t: float) -> void:
	_t = t
	_f = int(round(t * 60.0))
	if _dep != null:
		visible = _dep.deploy_on(_f)
	queue_redraw()


## 번쩍임 0..1: 남은 초가 바뀌는 순간 밝고 0.25초에 걸쳐 사그라든다. 마지막 FLICKER_FRAMES는 빠르게 떨린다.
func _flash(rem: int) -> float:
	if rem <= FLICKER_FRAMES:
		return 0.5 + 0.5 * cos(rem * TAU / 9.0)
	var since := posmod(-rem, 60)  # 마지막 정수 초 경계에서 지난 프레임
	return maxf(0.0, 1.0 - since / 15.0)


func _draw() -> void:
	if decor:
		_draw_decor()
		return
	if not (ability_on or strong):
		_curtain_circle(C_OFF, 0.35, 0.0)
		draw_arc(Vector2.ZERO, radius, 0, TAU, 64, Color(C_OFF, 0.35), 1.5, true)
		return
	var spin := spin_at(_f)
	var rem := frames_to_flip(_f)
	var c := C_CW if spin > 0 else C_CCW
	var fl := _flash(rem)
	draw_circle(Vector2.ZERO, radius, Color(c, 0.05 + 0.04 * fl))
	_curtain_circle(c, 0.55 + 0.35 * fl, _t)
	if strong_active():
		_draw_red(fl)
	draw_arc(Vector2.ZERO, radius, 0, TAU, 72, Color(c, 0.55 + 0.4 * fl), 2.0, true)
	# 림 위를 spin 방향으로 도는 화살촉(진행 방향 = 접선).
	for i in CHEVRONS:
		var a := i * TAU / CHEVRONS + spin * _t * 0.9
		var p := Vector2.RIGHT.rotated(a) * radius
		var tdir := Vector2.DOWN.rotated(a) * spin  # 시계(+) = 각도 증가 방향
		var nrm := p.normalized()
		var tip := p + tdir * 7.0
		draw_polyline(PackedVector2Array([tip - tdir * 9.0 + nrm * 6.0, tip, tip - tdir * 9.0 - nrm * 6.0]),
			Color(c.lightened(0.35), 0.9), 2.5, true)
	if steady_spin != 0:
		return
	# 남은 초 점(위쪽 림 밖, 가운데 정렬).
	var secs := ceili(rem / 60.0)
	for i in secs:
		var x := (i - (secs - 1) * 0.5) * 12.0
		var dp := Vector2(x, -radius - 12.0)
		draw_circle(dp, 4.5, Color(c, 0.25 + 0.3 * fl))
		draw_circle(dp, 2.6, Color(c.lightened(0.5), 0.85))


## T141b 캐링턴: 원 아랫단에 붉은 커튼(위로 갈수록 투명) + 림 바깥 붉은 겹 링 — 오로라가 붉은색까지 내려온 큰 폭풍.
func _draw_red(fl: float) -> void:
	var n := int(radius * 2.0 / STRIPE_GAP)
	var w := STRIPE_W * 0.5
	var lim := radius - 2.0
	for i in n + 1:
		var x := -radius + (i + 0.5) * STRIPE_GAP
		var xl := maxf(x - w, -lim)
		var xr := minf(x + w, lim)
		if xr - xl < 1.0:
			continue
		var hl := sqrt(radius * radius - xl * xl) - 2.0
		var hr := sqrt(radius * radius - xr * xr) - 2.0
		var sway := 0.5 + 0.25 * sin(_t * 1.7 + i * 1.3) + 0.25 * sin(_t * 0.9 + i * 2.9)
		var col := Color(C_RED, (0.16 + 0.14 * sway) * (0.7 + 0.3 * fl))
		var top := Color(C_RED, 0.0)
		draw_polygon(PackedVector2Array([Vector2(xl, hl), Vector2(xr, hr), Vector2(xr, hr * 0.15), Vector2(xl, hl * 0.15)]),
			PackedColorArray([col, col, top, top]))
	draw_arc(Vector2.ZERO, radius + 5.0, 0, TAU, 72, Color(C_RED, 0.35 + 0.35 * fl), 2.0, true)
	draw_arc(Vector2.ZERO, radius + 5.0, 0, TAU, 72, Color(C_RED, 0.1 + 0.1 * fl), 7.0, true)


## 원 안 세로 줄무늬 커튼: 줄마다 아래(원 아래 테두리)가 진하고 위로 투명해진다. 줄 밝기는 천천히 일렁인다.
func _curtain_circle(c: Color, alpha: float, t: float) -> void:
	var n := int(radius * 2.0 / STRIPE_GAP)
	var w := STRIPE_W * 0.5
	var lim := radius - 2.0
	for i in n + 1:
		var x := -radius + (i + 0.5) * STRIPE_GAP
		var xl := maxf(x - w, -lim)
		var xr := minf(x + w, lim)
		if xr - xl < 1.0:
			continue
		# 두 옆선을 각자 원 안 높이로 잘라 줄이 원 밖으로 삐져나오지 않게 한다.
		var hl := sqrt(radius * radius - xl * xl) - 2.0
		var hr := sqrt(radius * radius - xr * xr) - 2.0
		var sway := 0.5 + 0.25 * sin(t * 1.3 + i * 0.9) + 0.25 * sin(t * 0.7 + i * 2.3)
		var k := 0.3 + 0.6 * sway
		var col := Color(c, alpha * (0.12 + 0.16 * sway))
		var top := Color(col, 0.0)
		draw_polygon(PackedVector2Array([Vector2(xl, hl), Vector2(xr, hr), Vector2(xr, -hr * k), Vector2(xl, -hl * k)]),
			PackedColorArray([col, col, top, top]))


func _stripe(x: float, y_bottom: float, y_top: float, c: Color) -> void:
	var w := STRIPE_W * 0.5
	var pts := PackedVector2Array([Vector2(x - w, y_bottom), Vector2(x + w, y_bottom), Vector2(x + w, y_top), Vector2(x - w, y_top)])
	var top := Color(c, 0.0)
	draw_polygon(pts, PackedColorArray([c, c, top, top]))


## 장식 오로라: 사각형 안 물결 띠. 초록·보라가 천천히 섞인다(물리 없음이라 화살촉·점 없음).
func _draw_decor() -> void:
	var hw := decor_size.x * 0.5
	var hh := decor_size.y * 0.5
	var n := int(decor_size.x / STRIPE_GAP)
	for i in n + 1:
		var x := -hw + (i + 0.5) * STRIPE_GAP
		var u := (x + hw) / decor_size.x
		var wave := sin(u * 5.0 + _t * 0.6) * hh * 0.25
		var sway := 0.5 + 0.25 * sin(_t * 1.1 + i * 0.7) + 0.25 * sin(_t * 0.5 + i * 1.9)
		var c := C_CW.lerp(C_CCW, 0.5 + 0.5 * sin(u * 3.0 + _t * 0.25))
		var edge := minf(1.0, minf(u, 1.0 - u) * 6.0)  # 양 끝은 옅게
		_stripe(x, hh * 0.6 + wave, -hh + wave - hh * 0.3 * sway, Color(c, 0.11 * sway * edge))
