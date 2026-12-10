class_name SteamVeil
extends Node2D

## 서리·열 상쇄 김(T96j). 얼음 행성 서리 영역과 화염 행성 열 영역이 겹치는 렌즈 모양 안에 옅은 김 덩이를 그린다.
## 보이기 전용 — 상쇄 판정은 StageBase._apply_abilities(서리 + 열 → 둘 다 효과 없음, 시뮬 sim25). 움직임은 sim_tick(t)만.
## StageBase._ready가 attach_all()로 영역이 겹치는 얼음·화염 쌍마다 하나씩 붙인다. 둘 중 하나라도 능력이 꺼지면 숨긴다.

const STEAM_TEX := preload("res://assets/svg/effects/steam.svg")
## steam.svg 덩이 반경(viewBox 128, 중심 64).
const SVG_R := 48.0
## 렌즈 안 후보 점 수(황금각 나선). 두 원 안에 드는 점만 덩이가 된다.
const CANDIDATES := 120
const MAX_PUFFS := 18
## 덩이 한 개가 피어올라 사라지는 주기(초)와 그동안 떠오르는 거리(px).
const CYCLE := 4.0
const RISE := 18.0

var ice  # AbilityPlanet(ICE)
var fire  # AbilityPlanet(FIRE)
var _t := 0.0
var _pts: Array[Vector2] = []
var _size := 20.0
## attach_all이 넘기는 스테이지 공유 목록: 앞 김들이 이미 쓴 덩이 자리(T96k — 쌍이 여럿 겹치면 같은 자리에 쌓여 하얀 덩어리가 됐다).
var taken: Array[Vector2] = []


## 겹치는 얼음·화염 쌍마다 김 하나. 그룹은 자식 _ready에서 들어가므로 StageBase._ready에서 부른다.
static func attach_all(stage: Node) -> void:
	var planets := stage.get_tree().get_nodes_in_group("ability_planet")  # AbilityPlanet.GROUP (class_name 없음)
	var shared: Array[Vector2] = []
	for a in planets:
		if not a.has_method("is_ice") or not a.is_ice():
			continue
		for b in planets:
			if not b.has_method("is_fire") or not b.is_fire():
				continue
			if a.global_position.distance_to(b.global_position) < a.zone_radius() + b.zone_radius():
				var v := SteamVeil.new()
				v.name = "Steam_%s_%s" % [a.name, b.name]
				v.ice = a
				v.fire = b
				v.taken = shared
				stage.add_child(v)


func _ready() -> void:
	z_index = -1  # 우주선·행성·판 아래(T96k: 김 길 안을 지나는 우주선이 가려졌다), 배경 위
	add_to_group("sim_mover")
	_build()


## 렌즈 안 점: 작은 원 안 황금각 나선 점 중 두 영역 안(가장자리 여유 덩이 반쯤)인 것.
func _build() -> void:
	var ci: Vector2 = ice.global_position
	var cf: Vector2 = fire.global_position
	var ri: float = ice.zone_radius()
	var rf: float = fire.zone_radius()
	var depth := ri + rf - ci.distance_to(cf)  # 렌즈 두께
	_size = clampf(depth * 0.5, 18.0, 34.0)
	var c0 := ci if ri <= rf else cf
	var r0 := minf(ri, rf)
	var margin := _size * 0.25
	var all: Array[Vector2] = []
	for i in CANDIDATES:
		var p := c0 + Vector2.RIGHT.rotated(i * 2.39996) * r0 * sqrt((i + 0.5) / CANDIDATES)
		if p.distance_to(ci) < ri - margin and p.distance_to(cf) < rf - margin and not _near_taken(p):
			all.append(p)
	var step := maxf(1.0, float(all.size()) / MAX_PUFFS)  # 렌즈 전체에 고르게
	var k := 0.0
	while int(k) < all.size():
		_pts.append(all[int(k)])
		k += step
	taken.append_array(_pts)


## 다른 김이 이미 덩이를 둔 자리(덩이 크기 0.8배 안)는 건너뛴다.
func _near_taken(p: Vector2) -> bool:
	for q in taken:
		if p.distance_to(q) < _size * 0.8:
			return true
	return false


func sim_tick(t: float) -> void:
	_t = t
	queue_redraw()


func _draw() -> void:
	if not (ice.ability_on and fire.ability_on):
		return
	var sc := _size / SVG_R
	for i in _pts.size():
		var age := fposmod(_t / CYCLE + i * 0.37, 1.0)  # 덩이마다 위상이 다름
		var a := 0.25 + sin(age * PI) * 0.7  # 피어올랐다 사라짐
		var p := to_local(_pts[i]) + Vector2(0.0, -RISE * age)
		var s := sc * (0.8 + 0.4 * age)
		draw_set_transform(p, 0.0, Vector2.ONE * s)
		draw_texture(STEAM_TEX, -Vector2.ONE * 64.0, Color(1, 1, 1, a))
	draw_set_transform(Vector2.ZERO)
