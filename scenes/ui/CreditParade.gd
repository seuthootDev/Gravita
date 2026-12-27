class_name CreditParade
extends Node2D

## TCb 회상 비행(docs/tasks/TC-credits.md, PLAN TC "회상 비행"): 우주선 길 옆으로 1~150 기믹을 처음 나온 순서대로.
## 실제 프리팹을 그대로 쓰고 제 동작(sim_tick)으로 움직인다. 이름표 없음. Credits._parade(world 안, 우주선 뒤)에 붙는다.
## 시계는 Credits의 프레임 _f뿐(③-6). 항목마다 화면에 들기 조금 전부터 자기 시계 0으로 시작(표류·공전이 멀리 가 있지 않게).
## 기믹이 늘면 LIST에 한 줄(GIMMICKS 1·3절·초강화판 절 순서).

const DIRS := ["res://scenes/objects/planets/", "res://scenes/objects/space_objects/"]
const BASE_SCALE := 0.35
const Y_ROW := 92.0             # 길 위아래 띠(세계 px, 줌 2.4에 보이는 높이 ±135)
const NEAR := 520.0             # 카메라 가운데 ± 이 거리 안 항목만 보이고 돈다
const LEAD_F := 420             # 지나가는 프레임보다 이만큼 앞에서 항목 시계 시작

## 한 줄 = {p 프리팹, k 지나가는 프레임(기준점만), s 배율, y 위아래(-1 위·1 아래, 없으면 번갈아), set export 덮어쓰기,
## kids 딸림 [{p, set}] — set 값 "@main"은 본체 NodePath}. k 없는 줄은 앞뒤 기준점 사이를 같은 간격으로 채운다.
static var LIST: Array[Dictionary] = [
	# 단원 1: 행성·위성·소행성 → 블랙홀·웜홀
	{"p": "Planet_Rocky", "k": 260, "kids": [{"p": "Obstacle_NaturalSatellite", "set": {"orbit_target": "@main", "orbit_radius": 40.0}}]},
	{"p": "Planet_Ringed"},
	{"p": "Planet_Gas", "kids": [{"p": "Obstacle_ArtificialSatellite", "set": {"orbit_target": "@main", "orbit_radius": 36.0}}]},
	{"p": "Planet_Volcanic"},
	{"p": "Planet_Ice"},
	{"p": "Planet_Toxic"},
	{"p": "Obstacle_Asteroid", "set": {"drift_velocity": Vector2(-6, 2)}},
	{"p": "Obstacle_Debris", "set": {"drift_velocity": Vector2(5, -3)}},
	{"p": "BlackHole", "k": 750, "s": 0.3},
	{"p": "WormholeEndpoint"},
	{"p": "WormholeEndpoint", "set": {"portal_tint": Color(1.0, 0.75, 0.35)}},
	# 단원 2~3: 펄서·반사판·정거장 → 서리·화염
	{"p": "Pulsar", "k": 1050},
	{"p": "Reflector", "set": {"rotation_degrees": 30.0}},
	{"p": "ChargeStation"},
	{"p": "Planet_Frost"},
	{"p": "Planet_Blaze"},
	# 단원 4~11: 자기장·가스 → 태양·요정·플라즈마 → 은하수 길·지자기 → 바람·FRB → 제트·TGF → 마그네타·렌즈
	{"p": "Planet_Magnet"},
	{"p": "GasCloud", "set": {"radius": 70.0}},
	{"p": "Sun", "s": 0.25},
	{"p": "Planet_Sprite"},
	{"p": "PlasmaStorm"},
	{"p": "MilkyWay", "set": {"points": PackedVector2Array([Vector2(-110, 0), Vector2(0, -30), Vector2(110, 0)])}},
	{"p": "GeoStorm", "set": {"radius": 70.0}},
	{"p": "WindBelt", "set": {"size": Vector2(220, 70)}},
	{"p": "Planet_Frb"},
	{"p": "Planet_JetBlue"},
	{"p": "Planet_JetGiant"},
	{"p": "Planet_JetTgf"},
	{"p": "Planet_Magnetar"},
	{"p": "GravLens", "set": {"radii": Vector2(90, 60), "shift": Vector2(0, -30)}},
	# 단원 12~15: 외계 문명
	{"p": "Turret_Laser", "k": 2900, "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Turret_Shell", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Turret_Freeze", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Ally_Tanker", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Planet_Rocky", "kids": [{"p": "Turret_Gun", "set": {"target": "@main", "aim_deg": 0.0, "reach": 150.0}, "pos": Vector2(-170, 0)}]},
	{"p": "Rescue_Capsule", "set": {"drift_deg": 0.0, "drift_len": 400.0}},
	{"p": "Turret_Deploy", "set": {"aim_deg": 180.0, "reach": 160.0}, "kids": [{"p": "GeoStorm", "in": true, "name": "Payload", "pos": Vector2(-160, 0), "set": {"radius": 60.0, "steady_spin": -1}}]},
	# 단원 16~: 테서랙트 → 강화판
	{"p": "BlackHole_Orange", "k": 3650, "s": 0.3},
	{"p": "Planet_Lava"},
	{"p": "Planet_Ln2"},
	{"p": "Reflector_Boost", "set": {"rotation_degrees": -30.0}},
	{"p": "Pulsar_Ms"},
	{"p": "WindBelt_Solar", "set": {"size": Vector2(220, 70)}},
	{"p": "BlueGiant", "s": 0.25},
	{"p": "Obstacle_Comet", "set": {"drift_velocity": Vector2(-10, 0)}},
	{"p": "BlackHole_Sm", "s": 0.3},
	{"p": "DarkNebula"},
	{"p": "Planet_FrbRep"},
	{"p": "GeoStorm_Carrington", "set": {"radius": 70.0}},
	{"p": "PlasmaHurricane"},
	{"p": "Planet_JetBlueStrong"},
	{"p": "Planet_JetSuper"},
	{"p": "Planet_TgfStrong"},
	{"p": "Planet_SpriteGiant"},
	{"p": "Planet_MagnetarFlare"},
	{"p": "Planet_Magtail"},
	{"p": "WormholeEndpoint", "set": {"unstable": true}},
	{"p": "Turret_Rapid", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Planet_Rocky", "kids": [{"p": "Turret_GunRev", "set": {"target": "@main", "aim_deg": 0.0, "reach": 150.0}, "pos": Vector2(-170, 0)}]},
	{"p": "Turret_Cryo", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Turret_Burst", "set": {"aim_deg": 180.0, "reach": 180.0}},
	{"p": "Turret_DeployStrong", "set": {"aim_deg": 180.0, "reach": 160.0}, "kids": [{"p": "PlasmaStorm", "in": true, "name": "Payload", "pos": Vector2(-160, 0)}]},
	{"p": "EinsteinRing"},
	# 이중 테서랙트 → 초강화판(150) → 붕괴 블랙홀
	{"p": "BlackHole_Orange", "k": 5700, "s": 0.3, "kids": [{"p": "BlackHole_Orange", "pos": Vector2(160, 0)}]},
	{"p": "Reflector_Hyper", "set": {"rotation_degrees": 30.0}},
	{"p": "Obstacle_CometCollapse", "set": {"drift_velocity": Vector2(-10, 0)}},
	{"p": "WormholeEndpoint_Collapse"},
	{"p": "TidalGiant", "s": 0.25},
	{"p": "Planet_MagnetarCollapse"},
	{"p": "Planet_JetCollapse"},
	{"p": "PlasmaHurricane_Collapse"},
	{"p": "WindBelt_Accretion", "set": {"size": Vector2(220, 70)}},
	{"p": "Planet_SpriteBlack"},
	{"p": "CollapseHole", "k": 7050, "y": -1, "s": 0.3},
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
		holder.position = Vector2(ship_speed * _pass_f[i] + (0.5 - ship_screen_x) * view_w / zoom, y * Y_ROW)
		holder.scale = Vector2.ONE * float(e.get("s", BASE_SCALE))
		holder.visible = false
		add_child(holder)
		_spawn(holder, e, "Main", null)
		_items.append(holder)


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
		out[i] = int(LIST[i]["k"])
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
