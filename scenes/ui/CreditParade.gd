class_name CreditParade
extends Node2D

## TCb 회상 비행(docs/tasks/TC-credits.md, PLAN TC "회상 비행"): 우주선 길 옆으로 1~150 기믹을 처음 나온 순서대로.
## 실제 프리팹을 그대로 쓰고 제 동작(sim_tick)으로 움직인다. 이름표 없음. Credits._parade(world 안, 우주선 뒤)에 붙는다.
## 시계는 Credits의 프레임 _f뿐(③-6). 항목마다 화면에 들기 조금 전부터 자기 시계 0으로 시작(표류·공전이 멀리 가 있지 않게).
## 기믹이 늘면 LIST에 한 줄(GIMMICKS 1·3절·초강화판 절 순서).

const DIRS := ["res://scenes/objects/planets/", "res://scenes/objects/space_objects/"]
const BASE_SCALE := 1.0          # 게임 속 우주선 : 기믹 비율 그대로(사람 2026-12-28 "리얼 사이즈 느낌")
const CLEAR := 36.0              # 길 가운데 ± 이 폭은 비움(우주선·글 자리). 기믹 중심 y = CLEAR + 그림 반높이 → 큰 것은 화면 밖으로 넘침
const Y_MIN := 62.0
const NEAR := 520.0             # 카메라 가운데 ± 이 거리 안 항목만 보이고 돈다
const PACE := 1.7               # 표의 k 프레임을 이만큼 늘린다(천천히). 항목 사이 거리는 그대로
const LEAD_F := 420             # 지나가는 프레임보다 이만큼 앞에서 항목 시계 시작

## 한 줄 = {p 프리팹, k 지나가는 프레임(기준점만), s 배율, r 반높이(직접 그리는 기믹, 없으면 Sprite2D로 잼), y 위아래(-1 위·1 아래, 없으면 번갈아), set export 덮어쓰기,
## kids 딸림 [{p, set}] — set 값 "@main"은 본체 NodePath}. k 없는 줄은 앞뒤 기준점 사이를 같은 간격으로 채운다.
static var LIST: Array[Dictionary] = [
	# 단원 1: 행성·위성·소행성 → 블랙홀·웜홀
	{"p": "Planet_Rocky", "k": 260, "kids": [{"p": "Obstacle_NaturalSatellite", "set": {"orbit_target": "@main", "orbit_radius": 84.0}}]},
	{"p": "Planet_Ringed"},
	{"p": "Planet_Gas", "kids": [{"p": "Obstacle_ArtificialSatellite", "set": {"orbit_target": "@main", "orbit_radius": 84.0}}]},
	{"p": "Planet_Volcanic"},
	{"p": "Planet_Ice"},
	{"p": "Planet_Toxic"},
	{"p": "Obstacle_Asteroid", "set": {"drift_velocity": Vector2(-6, 2)}},
	{"p": "Obstacle_Debris", "set": {"drift_velocity": Vector2(5, -3)}},
	{"p": "BlackHole", "k": 750},
	{"p": "WormholeEndpoint"},
	{"p": "WormholeEndpoint", "set": {"portal_tint": Color(1.0, 0.75, 0.35)}},
	# 단원 2~3: 펄서·반사판·정거장 → 서리·화염
	{"p": "Pulsar", "k": 1150},
	{"p": "Reflector", "set": {"rotation_degrees": 30.0}},
	{"p": "ChargeStation"},
	{"p": "Planet_Frost"},
	{"p": "Planet_Blaze", "k": 1500},
	# 단원 4~11: 자기장·가스 → 태양·요정·플라즈마 → 은하수 길·지자기 → 바람·FRB → 제트·TGF → 마그네타·렌즈
	{"p": "Planet_Magnet"},
	{"p": "GasCloud", "set": {"radius": 70.0}},
	{"p": "Sun"},
	{"p": "Planet_Sprite"},
	{"p": "PlasmaStorm"},
	{"p": "MilkyWay", "set": {"points": PackedVector2Array([Vector2(-110, 0), Vector2(0, -30), Vector2(110, 0)])}},
	{"p": "GeoStorm", "r": 78.0, "set": {"radius": 70.0}},
	{"p": "WindBelt", "set": {"size": Vector2(220, 70)}},
	{"p": "Planet_Frb"},
	{"p": "Planet_JetBlue", "y": -1},
	{"p": "Planet_JetGiant", "y": -1},
	{"p": "Planet_JetTgf", "y": -1},
	{"p": "Planet_Magnetar"},
	{"p": "GravLens", "r": 66.0, "set": {"radii": Vector2(90, 60), "shift": Vector2(0, -30)}},
	# 단원 12~15: 외계 문명
	{"p": "Turret_Laser", "k": 3300, "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Turret_Shell", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Turret_Freeze", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Ally_Tanker", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Planet_Rocky", "kids": [{"p": "Turret_Gun", "set": {"target": "@main", "aim_deg": 0.0, "reach": 150.0}, "pos": Vector2(-170, 0)}]},
	{"p": "Rescue_Capsule", "set": {"drift_deg": 0.0, "drift_len": 400.0}},
	{"p": "Turret_Deploy", "set": {"aim_deg": 180.0, "reach": 160.0}, "kids": [{"p": "GeoStorm", "in": true, "name": "Payload", "pos": Vector2(-160, 0), "set": {"radius": 60.0, "steady_spin": -1}}]},
	# 단원 16~: 테서랙트 → 강화판
	{"p": "BlackHole_Orange", "k": 4500},
	{"p": "Planet_Lava"},
	{"p": "Planet_Ln2"},
	{"p": "Reflector_Boost", "set": {"rotation_degrees": -30.0}},
	{"p": "Pulsar_Ms"},
	{"p": "WindBelt_Solar", "set": {"size": Vector2(220, 70)}},
	{"p": "BlueGiant"},
	{"p": "Obstacle_Comet", "set": {"drift_velocity": Vector2(-10, 0)}},
	{"p": "BlackHole_Sm"},
	{"p": "DarkNebula"},
	{"p": "Planet_FrbRep"},
	{"p": "GeoStorm_Carrington", "r": 84.0, "set": {"radius": 70.0}},
	{"p": "PlasmaHurricane"},
	{"p": "Planet_JetBlueStrong", "y": -1},
	{"p": "Planet_JetSuper", "y": -1},
	{"p": "Planet_TgfStrong", "y": -1},
	{"p": "Planet_SpriteGiant"},
	{"p": "Planet_MagnetarFlare"},
	{"p": "Planet_Magtail"},
	{"p": "WormholeEndpoint", "set": {"unstable": true}},
	{"p": "Turret_Rapid", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Planet_Rocky", "kids": [{"p": "Turret_GunRev", "set": {"target": "@main", "aim_deg": 0.0, "reach": 150.0}, "pos": Vector2(-170, 0)}]},
	{"p": "Turret_Cryo", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Turret_Burst", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Turret_DeployStrong", "set": {"aim_deg": 180.0, "reach": 160.0}, "kids": [{"p": "PlasmaStorm", "in": true, "name": "Payload", "pos": Vector2(-160, 0)}]},
	{"p": "EinsteinRing", "r": 125.0},
	# 이중 테서랙트 → 초강화판(150) → 붕괴 블랙홀
	{"p": "BlackHole_Orange", "k": 5700, "kids": [{"p": "BlackHole_Orange", "pos": Vector2(160, 0)}]},
	{"p": "Reflector_Hyper", "set": {"rotation_degrees": 30.0}},
	{"p": "Obstacle_CometCollapse", "set": {"drift_velocity": Vector2(-10, 0)}},
	{"p": "WormholeEndpoint_Collapse"},
	{"p": "TidalGiant"},
	{"p": "Planet_MagnetarCollapse"},
	{"p": "Planet_JetCollapse", "y": -1},
	{"p": "PlasmaHurricane_Collapse"},
	{"p": "WindBelt_Accretion", "set": {"size": Vector2(220, 70)}},
	{"p": "Planet_SpriteBlack"},
	{"p": "CollapseHole", "k": 6900, "y": 1, "s": 1.7},
]

var _items: Array[Node2D] = []   # LIST 줄마다 담는 그릇(위치·배율)
var _pass_f: PackedInt32Array = []


## view_w = 화면 폭, ship_speed·ship_screen_x·zoom = Credits 비행 상수(지나가는 프레임 → 그 프레임 카메라 가운데 x).
func build(view_w: float, ship_speed: float, ship_screen_x: float, zoom: float) -> void:
	_pass_f = pass_frames()
	var side := 1.0
	for i in LIST.size():
		var e: Dictionary = LIST[i]
		var holder := Node2D.new()
		holder.name = "P%02d_%s" % [i, e["p"]]
		var y := float(e.get("y", side))
		side = -side
		holder.scale = Vector2.ONE * float(e.get("s", BASE_SCALE))
		holder.visible = false
		add_child(holder)
		_spawn(holder, e, "Main", null)
		for v in holder.find_children("GravityViz*", "", true, false):
			v.visible = false  # 게임 비율에선 중력 범위 점선 원이 화면보다 커서 글 위를 지나감 — 몸체만 보인다
		var half := float(e.get("r", _half_height(holder.get_node("Main")))) * holder.scale.y
		holder.position = Vector2(ship_speed * _pass_f[i] + (0.5 - ship_screen_x) * view_w / zoom, y * maxf(CLEAR + half, Y_MIN))
		_items.append(holder)


## 본체 그림(Sprite2D)의 반높이(본체 원점 기준, 배율 1).
static func _half_height(n: Node2D) -> float:
	var h := 0.0
	for sp in n.find_children("*", "Sprite2D", true, false):
		if sp.texture == null:
			continue
		var r: Rect2 = n.global_transform.affine_inverse() * sp.global_transform * sp.get_rect()
		h = maxf(h, maxf(absf(r.position.y), absf(r.end.y)))
	return h


func _spawn(holder: Node2D, e: Dictionary, nm: String, main: Node) -> Node2D:
	var path := ""
	for d in DIRS:
		if ResourceLoader.exists(d + String(e["p"]) + ".tscn"):
			path = d + String(e["p"]) + ".tscn"
	var n := (load(path) as PackedScene).instantiate() as Node2D
	n.name = String(e.get("name", nm))
	n.position = e.get("pos", Vector2.ZERO)
	var sets: Dictionary = e.get("set", {})
	for key in sets:
		var v = sets[key]
		n.set(key, NodePath("../Main") if v is String and v == "@main" else v)  # 딸림은 본체 옆(그릇 안)
	for k in e.get("kids", []):
		if k.get("in", false):  # 본체 자식(설치탄 Payload 등) — 본체 _ready 전에 붙인다
			_spawn(n, k, "Kid", null)
	holder.add_child(n)
	if main == null:
		for k in e.get("kids", []):
			if not k.get("in", false):
				_spawn(holder, k, "Kid", n)
	return n


## 줄마다 지나가는 프레임: k 기준점은 그대로, 사이는 같은 간격.
static func pass_frames() -> PackedInt32Array:
	var out := PackedInt32Array()
	out.resize(LIST.size())
	var last := -1
	for i in LIST.size():
		if not LIST[i].has("k"):
			continue
		out[i] = roundi(float(LIST[i]["k"]) * PACE)
		if last >= 0:
			for j in range(last + 1, i):
				out[j] = roundi(lerpf(out[last], out[i], float(j - last) / (i - last)))
		last = i
	return out


## 매 프레임 Credits가 부른다: 카메라 근처 항목만 보이고 자기 시계로 sim_tick.
func tick(f: int, cam_x: float) -> void:
	for i in _items.size():
		var h := _items[i]
		var near := absf(h.position.x - cam_x) < NEAR
		h.visible = near
		if not near:
			continue
		var t := float(maxi(f - (_pass_f[i] - LEAD_F), 0)) / 60.0
		_tick_tree(h, t)


func _tick_tree(n: Node, t: float) -> void:
	for c in n.get_children():
		if c.is_in_group("sim_mover") and c.has_method("sim_tick"):
			c.sim_tick(t)
		_tick_tree(c, t)
