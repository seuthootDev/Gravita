@tool
extends "res://scenes/objects/planets/PlanetGravity.gd"

## 능력 행성(T30, 단원 3). 중력·충돌·크기는 보통 행성과 같다(등급 표). 능력은 BodyClass 능력 표 한 곳.
## 판정은 StageBase._apply_abilities()가 출발 뒤 매 프레임 in_zone()으로 한다(Area 지연 없음, 시뮬 sim12와 같은 식).
## 특수 효과(영역 링·얼음 결정·불씨)는 보이기만 하고 sim_tick(t)으로만 움직인다. ability_on=false면 능력도 효과도 꺼진다
## (T36 능력 무효 아이템, ReplayRunner `ability_off`).
## T42: 자기장(MAG) = 영역 안에서 속도 방향만 spin 쪽으로 돈다(StageBase._apply_abilities). 자기력선이 spin 방향으로 돈다.

const GROUP := "ability_planet"
enum Ability { ICE, FIRE, MAG }

@export var ability: Ability = Ability.ICE:
	set(value):
		ability = value
		queue_redraw()

## 자기장 회전 방향(T42): 1 = 화면에서 시계 방향, −1 = 반시계. ICE·FIRE에는 쓰지 않는다.
@export_enum("반시계:-1", "시계:1") var spin := 1:
	set(value):
		spin = value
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


## 능력 무효 아이템 대상 표시(GameState.item_fits). 가스 구름도 같은 메서드를 가진다.
func is_ability_object() -> bool:
	return true


func zone_radius() -> float:
	match ability:
		Ability.ICE:
			return body_radius + BodyClass.FROST_MARGIN
		Ability.FIRE:
			return body_radius + BodyClass.HEAT_MARGIN
	return body_radius + BodyClass.MAG_MARGIN


## 우주선 중심이 능력 영역 안인가. 능력이 꺼졌으면 늘 false.
func in_zone(world_pos: Vector2) -> bool:
	return ability_on and world_pos.distance_to(global_position) < zone_radius()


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
