@tool
extends "res://scenes/objects/planets/PlanetGravity.gd"

## 능력 행성(T30, 단원 3). 중력·충돌·크기는 보통 행성과 같다(등급 표). 능력은 BodyClass 능력 표 한 곳.
## 판정은 StageBase._apply_abilities()가 출발 뒤 매 프레임 in_zone()으로 한다(Area 지연 없음, 시뮬 sim12와 같은 식).
## 특수 효과(영역 링·얼음 결정·불씨)는 보이기만 하고 sim_tick(t)으로만 움직인다. ability_on=false면 능력도 효과도 꺼진다
## (T36 능력 무효 아이템, ReplayRunner `ability_off`).
## T42: 자기장(MAG) = 영역 안에서 속도 방향만 spin 쪽으로 돈다(StageBase._apply_abilities). 자기력선이 spin 방향으로 돈다.
## T58: 붉은 요정(SPRITE) = fan_dir_deg 쪽 부채꼴(몸체 + 30 ~ 영향권, ±40°) 안이면 연료가 차고 열이 오른다(화염과 같은 게이지).

## T74: 바람(WIND, 금성 초회전) = 고리(몸체 + WIND_MARGIN ~ 영향권 × WIND_OUTER) 안이면 접선 × spin 방향 고정 가속
##   (StageBase가 중력과 같은 자리에서 wind_accel()을 더한다, 연료 안 씀, 상한 그대로). 구름 줄무늬 호가 spin 방향으로 돈다.

## T76a: 전파 돌풍(FRB) = BodyClass.FRB_PERIOD_F 프레임마다 몸체에서 고리 파면이 퍼지고(영향권에서 사라짐), 파면이 우주선을
##   지나는 프레임에 바깥쪽으로 FRB_PUSH를 한 번(파면 하나에 한 번). 영역 능력이 아니라 in_zone은 늘 false.
##   StageBase._frb_accel()이 바람과 같은 자리에서 frb_push()/DT를 더한다. 터지기 FRB_WARN_F 프레임 전부터 몸체 둘레가 차오른다.

const GROUP := "ability_planet"
enum Ability { ICE, FIRE, MAG, SPRITE, WIND, FRB }

@export var ability: Ability = Ability.ICE:
	set(value):
		ability = value
		queue_redraw()

## 자기장 회전 방향(T42): 1 = 화면에서 시계 방향, −1 = 반시계. ICE·FIRE에는 쓰지 않는다.
@export_enum("반시계:-1", "시계:1") var spin := 1:
	set(value):
		spin = value
		queue_redraw()

## 붉은 요정 부채꼴 방향(도, T58): 90 = 화면 아래, 0 = 오른쪽. SPRITE에만 쓴다.
@export var fan_dir_deg := 90.0:
	set(value):
		fan_dir_deg = value
		queue_redraw()

## 전파 돌풍 위상(초, T76a): 프레임 f의 파면 나이 = (f + round(burst_phase·60)) % FRB_PERIOD_F. 0 = 프레임 0에 터짐. FRB에만 쓴다.
@export var burst_phase := 0.0:
	set(value):
		burst_phase = value
		queue_redraw()

var ability_on := true:
	set(value):
		ability_on = value
		queue_redraw()

var _t := 0.0

const C_FROST := Color(0.75, 0.92, 1.0)
const C_HEAT := Color(1.0, 0.55, 0.24)
const C_EMBER_HOT := Color(1.0, 0.86, 0.45)
const C_EMBER_COOL := Color(1.0, 0.33, 0.2)
const C_MAG := Color(1.0, 0.95, 0.48)
const C_SPRITE := Color(1.0, 0.25, 0.3)
const C_SPRITE_HOT := Color(1.0, 0.62, 0.7)
const C_WIND := Color(1.0, 0.86, 0.62)
const C_FRB := Color(0.4, 1.0, 0.85)
const BOLTS := 7
const CRYSTALS := 8
const EMBERS := 10


func _ready() -> void:
	super._ready()
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)


func is_ice() -> bool:
	return ability == Ability.ICE


func is_fire() -> bool:
	return ability == Ability.FIRE


func is_mag() -> bool:
	return ability == Ability.MAG


func is_sprite() -> bool:
	return ability == Ability.SPRITE


func is_wind() -> bool:
	return ability == Ability.WIND


## 바람 고리 안이면 접선 가속(px/s²), 밖이거나 능력이 꺼졌으면 0. spin 1 = 화면 시계.
func wind_accel(world_pos: Vector2) -> Vector2:
	if ability != Ability.WIND or not in_zone(world_pos):
		return Vector2.ZERO
	var rel := world_pos - global_position
	return rel.normalized().rotated(PI / 2.0) * float(spin) * BodyClass.WIND_ACCEL


func is_frb() -> bool:
	return ability == Ability.FRB


func _frb_shift() -> int:
	return roundi(burst_phase * 60.0)


## 프레임 f의 파면 반경(몸체에서 출발). 영향권에 닿으면 사라진다 → 살아 있음은 frb_front(f) < gravity_radius.
func frb_front(f: int) -> float:
	var k := posmod(f + _frb_shift(), BodyClass.FRB_PERIOD_F)
	return body_radius + k * BodyClass.FRB_STEP


## 마지막으로 민 파면 번호(파면 하나는 한 번만 민다).
var _frb_last_wave := -2147483648


## 파면이 이번 프레임에 우주선을 지났으면 바깥쪽 속도(px/s)를, 아니면 0. 지남 = 직전 프레임 시작 위치(prev)는 그때 파면 밖,
## 이번 프레임 시작 위치(pos)는 지금 파면 안(경계 포함). 능력이 꺼졌으면 0. 시뮬 sim18과 같은 식.
func frb_push(prev: Vector2, pos: Vector2, f: int) -> Vector2:
	if ability != Ability.FRB or not ability_on:
		return Vector2.ZERO
	var g := f + _frb_shift()
	var wave := floori(float(g) / BodyClass.FRB_PERIOD_F)
	if wave == _frb_last_wave:
		return Vector2.ZERO
	var k := g - wave * BodyClass.FRB_PERIOD_F
	var r_now := body_radius + k * BodyClass.FRB_STEP
	if r_now >= gravity_radius:
		return Vector2.ZERO
	var r_prev := body_radius + (k - 1) * BodyClass.FRB_STEP
	var d := pos.distance_to(global_position)
	if d > r_now or prev.distance_to(global_position) <= r_prev:
		return Vector2.ZERO
	_frb_last_wave = wave
	return (pos - global_position).normalized() * BodyClass.FRB_PUSH


## 열 게이지를 올리는 능력인가(화염·붉은 요정). StageBase.has_heat_planet이 HUD 열 게이지를 보일지 정한다.
func is_hot() -> bool:
	return ability == Ability.FIRE or ability == Ability.SPRITE


## 능력 무효 아이템 대상 표시(GameState.item_fits). 가스 구름도 같은 메서드를 가진다.
func is_ability_object() -> bool:
	return true


func zone_radius() -> float:
	match ability:
		Ability.ICE:
			return body_radius + BodyClass.FROST_MARGIN
		Ability.FIRE:
			return body_radius + BodyClass.HEAT_MARGIN
		Ability.SPRITE:
			return gravity_radius
		Ability.WIND:
			return gravity_radius * BodyClass.WIND_OUTER
		Ability.FRB:
			return gravity_radius
	return body_radius + BodyClass.MAG_MARGIN


## 붉은 요정 부채꼴·바람 고리 안쪽 반경.
func fan_inner() -> float:
	if ability == Ability.WIND:
		return body_radius + BodyClass.WIND_MARGIN
	return body_radius + BodyClass.SPRITE_MARGIN


## 우주선 중심이 능력 영역 안인가. 능력이 꺼졌으면 늘 false.
func in_zone(world_pos: Vector2) -> bool:
	if not ability_on or ability == Ability.FRB:
		return false
	var d := world_pos.distance_to(global_position)
	if ability == Ability.WIND:
		return d >= fan_inner() and d < zone_radius()
	if ability != Ability.SPRITE:
		return d < zone_radius()
	if d < fan_inner() or d >= zone_radius():
		return false
	var rel := world_pos - global_position
	return absf(angle_difference(deg_to_rad(fan_dir_deg), rel.angle())) <= deg_to_rad(BodyClass.SPRITE_HALF_ANGLE)


func sim_tick(t: float) -> void:
	super.sim_tick(t)
	_t = t
	queue_redraw()


func _draw() -> void:
	if not ability_on:
		return
	var zr := zone_radius()
	match ability:
		Ability.ICE:
			_draw_frost(zr)
		Ability.FIRE:
			_draw_heat(zr)
		Ability.MAG:
			_draw_mag(zr)
		Ability.SPRITE:
			_draw_sprite(zr)
		Ability.WIND:
			_draw_wind(zr)
		Ability.FRB:
			_draw_frb(zr)


## 전파 돌풍: 예고(터지기 FRB_WARN_F 프레임 전부터 몸체 둘레 호가 위에서 시계로 한 바퀴 차오르며 밝아짐) +
## 파면(반경 frb_front 링, 영향권에 가까울수록 옅어짐) + 뒤따르는 옅은 잔물결 링 둘. 프레임은 sim_time에서 계산(그림만).
func _draw_frb(zr: float) -> void:
	var f := roundi(_t * 60.0)
	var k := posmod(f + _frb_shift(), BodyClass.FRB_PERIOD_F)
	var rb := body_radius
	# 늘 보이는 몸체 둘레 얇은 링(어떤 행성인지 알려 줌).
	draw_arc(Vector2.ZERO, rb + 7.0, 0.0, TAU, 64, Color(C_FRB, 0.22), 2.0, true)
	var warn_k := BodyClass.FRB_PERIOD_F - BodyClass.FRB_WARN_F
	if k >= warn_k:
		var u := float(k - warn_k) / BodyClass.FRB_WARN_F  # 0 → 1
		var a0 := -PI / 2.0
		draw_arc(Vector2.ZERO, rb + 7.0, a0, a0 + TAU * u, 64, Color(C_FRB, 0.5 + 0.45 * u), 4.0, true)
		draw_arc(Vector2.ZERO, rb + 7.0, a0, a0 + TAU * u, 64, Color(C_FRB, 0.12 + 0.18 * u), 12.0, true)
	var r := rb + k * BodyClass.FRB_STEP
	if r < zr:
		var fade := 1.0 - (r - rb) / (zr - rb)  # 1 → 0
		# 터진 직후 몸체 번쩍임.
		if k < 8:
			draw_circle(Vector2.ZERO, rb + 10.0, Color(C_FRB, 0.25 * (1.0 - k / 8.0)))
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 96, Color(C_FRB, 0.18 * fade + 0.05), 10.0, true)
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 96, Color(C_FRB, 0.55 * fade + 0.3), 2.5, true)
		for j in 2:
			var rr := r - 14.0 * (j + 1)
			if rr > rb + 4.0:
				draw_arc(Vector2.ZERO, rr, 0.0, TAU, 96, Color(C_FRB, (0.22 - 0.08 * j) * fade), 1.5, true)


## 바람 고리: 옅은 연노랑 고리 면 + 안·밖 경계 + spin 방향으로 도는 구름 줄무늬 호(세 겹, 안쪽이 빠름) + 화살촉.
func _draw_wind(zr: float) -> void:
	var r0 := fan_inner()
	# 고리 면 = 두 반원 다각형(굵은 draw_arc 한 바퀴는 시작·끝이 겹쳐 가로 이음선이 보였다).
	for half in 2:
		var poly := PackedVector2Array()
		for i in 33:
			poly.append(Vector2.from_angle(PI * (half + i / 32.0)) * zr)
		for i in 33:
			poly.append(Vector2.from_angle(PI * (half + 1.0 - i / 32.0)) * r0)
		draw_colored_polygon(poly, Color(C_WIND, 0.06))
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(C_WIND, 0.5), 2.0, true)
	draw_arc(Vector2.ZERO, r0, 0.0, TAU, 64, Color(C_WIND, 0.3), 1.5, true)
	var s := float(spin)
	var span := zr - r0
	for band in 3:
		var r := r0 + span * (0.22 + 0.28 * band)
		var n := 4 + band
		var speed := 0.9 - 0.2 * band  # rad/s(그림만): 안쪽이 빠르게 돈다
		var arc_len := 0.7 - 0.1 * band
		for i in n:
			var a0 := i * TAU / n + s * _t * speed + band * 0.5
			var a1 := a0 + arc_len
			# 구름 줄: 굵고 옅은 호 위에 가는 밝은 호(뭉게뭉게 보이게).
			draw_arc(Vector2.ZERO, r, a0, a1, 16, Color(C_WIND, 0.16), 9.0, true)
			draw_arc(Vector2.ZERO, r, a0 + 0.05, a1 - 0.05, 16, Color(C_WIND, 0.6), 2.0, true)
			var tip_a := a1 if s > 0 else a0
			var tip := Vector2.RIGHT.rotated(tip_a) * r
			var fwd := Vector2.RIGHT.rotated(tip_a + s * PI / 2.0)
			var side := Vector2.RIGHT.rotated(tip_a)
			draw_colored_polygon(PackedVector2Array([tip + fwd * 7.0, tip - fwd * 2.0 + side * 5.0, tip - fwd * 2.0 - side * 5.0]),
				Color(C_WIND, 0.9))


## 서리 영역: 옅은 원판 + 실선 링 + 영역 안을 천천히 도는 얼음 결정(4각 별).
func _draw_frost(zr: float) -> void:
	draw_circle(Vector2.ZERO, zr, Color(C_FROST, 0.07))
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(C_FROST, 0.55), 2.0, true)
	draw_arc(Vector2.ZERO, zr - 5.0, 0.0, TAU, 96, Color(C_FROST, 0.18), 1.0, true)
	var span := zr - body_radius
	for i in CRYSTALS:
		var a := i * TAU / CRYSTALS + _t * 0.18
		var r := body_radius + span * (0.45 + 0.3 * sin(_t * 0.9 + i * 1.7))
		var c := Vector2.RIGHT.rotated(a) * r
		var s := 4.5 + 1.5 * sin(_t * 1.3 + i)
		var rot := _t * 0.8 + i
		var pts := PackedVector2Array()
		for k in 8:
			var rr := s if k % 2 == 0 else s * 0.35
			pts.append(c + Vector2.RIGHT.rotated(rot + k * TAU / 8.0) * rr)
		draw_colored_polygon(pts, Color(1, 1, 1, 0.85))


## 열 영역: 옅은 주황 원판 + 맥동하는 링 + 도는 열기 호 + 표면에서 밖으로 올라가며 식는 불씨.
func _draw_heat(zr: float) -> void:
	draw_circle(Vector2.ZERO, zr, Color(C_HEAT, 0.07))
	# 일렁임: 둥근 링(밝기 맥동) + 안쪽에서 도는 짧은 호들. 링 자체는 둥글게 둬서 판정 경계가 흔들려 보이지 않게 한다.
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(C_HEAT, 0.5 + 0.15 * sin(_t * 4.0)), 2.0, true)
	for i in 12:
		var a0 := i * TAU / 12.0 + _t * 0.5
		var rr := zr - 6.0 - 3.0 * sin(_t * 3.0 + i * 1.3)
		draw_arc(Vector2.ZERO, rr, a0, a0 + 0.28, 8, Color(C_EMBER_HOT, 0.4), 1.5, true)
	var span := zr - body_radius
	for i in EMBERS:
		var u := fposmod(_t * 0.45 + i * 0.37, 1.0)
		var a := i * TAU / EMBERS + 0.35 * sin(_t * 0.7 + i)
		var c := Vector2.RIGHT.rotated(a) * (body_radius + span * u * 0.95)
		var col := C_EMBER_HOT.lerp(C_EMBER_COOL, u)
		col.a = 0.9 * (1.0 - u)
		draw_circle(c, 1.5 + 3.0 * (1.0 - u), col)


## 자기장 영역: 옅은 원판 + 링 + spin 방향으로 도는 자기력선 호(화살촉) 두 겹. 도는 방향 = 우주선이 꺾이는 방향.
func _draw_mag(zr: float) -> void:
	draw_circle(Vector2.ZERO, zr, Color(C_MAG, 0.06))
	draw_arc(Vector2.ZERO, zr, 0.0, TAU, 96, Color(C_MAG, 0.55), 2.0, true)
	var s := float(spin)
	var span := zr - body_radius
	for ring in 2:
		var r := body_radius + span * (0.42 if ring == 0 else 0.78)
		var n := 5 if ring == 0 else 7
		var speed := 0.9 if ring == 0 else 0.6
		var arc_len := 0.55 if ring == 0 else 0.42
		for i in n:
			var a0 := i * TAU / n + s * _t * speed + ring * 0.3
			var a1 := a0 + arc_len
			draw_arc(Vector2.ZERO, r, a0, a1, 12, Color(C_MAG, 0.75), 2.0, true)
			# 화살촉: 호의 앞쪽 끝(spin 방향)에.
			var tip_a := a1 if s > 0 else a0
			var tip := Vector2.RIGHT.rotated(tip_a) * r
			var fwd := Vector2.RIGHT.rotated(tip_a + s * PI / 2.0)
			var side := Vector2.RIGHT.rotated(tip_a)
			draw_colored_polygon(PackedVector2Array([tip + fwd * 6.0, tip - fwd * 2.0 + side * 4.5, tip - fwd * 2.0 - side * 4.5]),
				Color(C_MAG, 0.9))


## 붉은 요정 영역: 옅은 붉은 부채꼴 + 가장자리 선 + 행성에서 아래로 갈라져 내려오는 깜빡이는 번개 + 위쪽 희미한 헤일로.
## 번개 모양은 sim_time을 0.1초 칸으로 나눈 값으로 정한다(결정적, 판정과 무관).
func _draw_sprite(zr: float) -> void:
	var c := deg_to_rad(fan_dir_deg)
	var half := deg_to_rad(BodyClass.SPRITE_HALF_ANGLE)
	var r0 := fan_inner()
	# 헤일로: 부채꼴 반대쪽(위)에 반투명 호 두 겹.
	draw_arc(Vector2.ZERO, body_radius + 10.0, c + PI - 1.1, c + PI + 1.1, 32, Color(C_SPRITE, 0.22), 6.0, true)
	draw_arc(Vector2.ZERO, body_radius + 18.0, c + PI - 0.8, c + PI + 0.8, 32, Color(C_SPRITE, 0.1), 8.0, true)
	# 부채꼴 면과 테두리(판정 경계).
	var poly := PackedVector2Array()
	for i in 25:
		poly.append(Vector2.from_angle(c - half + 2.0 * half * i / 24.0) * zr)
	for i in 25:
		poly.append(Vector2.from_angle(c + half - 2.0 * half * i / 24.0) * r0)
	draw_colored_polygon(poly, Color(C_SPRITE, 0.08))
	draw_arc(Vector2.ZERO, zr, c - half, c + half, 32, Color(C_SPRITE, 0.55), 2.0, true)
	draw_arc(Vector2.ZERO, r0, c - half, c + half, 16, Color(C_SPRITE, 0.35), 1.5, true)
	for e: float in [-1.0, 1.0]:
		var a: float = c + e * half
		draw_line(Vector2.from_angle(a) * r0, Vector2.from_angle(a) * zr, Color(C_SPRITE, 0.4), 1.5, true)
	# 번개: 몸체 가장자리에서 바깥으로 갈라지는 지그재그 선(해파리 촉수).
	var tick := int(floor(_t * 10.0))
	for i in BOLTS:
		var flick := sin(tick * 1.7 + i * 2.3)
		if flick < -0.35:
			continue
		var base_a := c - half * 0.85 + 1.7 * half * (i + 0.5) / BOLTS
		var pts := PackedVector2Array([Vector2.from_angle(base_a) * (body_radius + 4.0)])
		var a := base_a
		var steps := 6
		for k in range(1, steps + 1):
			a += 0.09 * sin(tick * 0.9 + i * 3.1 + k * 1.9)
			a = clampf(a, c - half, c + half)
			var rr := lerpf(body_radius + 4.0, zr * (0.75 + 0.2 * absf(sin(i * 1.3 + tick * 0.3))), float(k) / steps)
			pts.append(Vector2.from_angle(a) * rr)
		var alpha := 0.45 + 0.4 * flick
		draw_polyline(pts, Color(C_SPRITE, alpha * 0.45), 4.0, true)
		draw_polyline(pts, Color(C_SPRITE_HOT, alpha), 1.5, true)
