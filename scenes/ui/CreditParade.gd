class_name CreditParade
extends Node2D

## TCb 회상 비행(docs/tasks/TC-credits.md, PLAN TC "회상 비행"): 우주선 길 옆으로 1~150 기믹을 처음 나온 순서대로(글이 부르는 순서와 어긋나는 것만 글에 맞춰 옮김: 화염→서리 · 지자기 폭풍→렌즈 · 구조 캡슐, 사람 2026-12-28).
## 실제 프리팹을 그대로 쓰고 제 동작(sim_tick)으로 움직인다. 이름표 없음. Credits._parade(world 안, 우주선 뒤)에 붙는다.
## 시계는 Credits의 프레임 _f뿐(③-6). 항목마다 화면에 들기 조금 전부터 자기 시계 0으로 시작(표류·공전이 멀리 가 있지 않게).
## 기믹이 늘면 LIST에 한 줄(GIMMICKS 1·3절·초강화판 절 순서).

const DIRS := ["res://scenes/objects/planets/", "res://scenes/objects/space_objects/"]
const NEAR := 520.0             # 카메라 가운데 ± 이 거리 안 항목만 보이고 돈다
const PACE := 1.7               # 표의 k 프레임을 이만큼 늘린다(천천히). 항목 사이 거리는 그대로
const LEAD_F := 420             # 지나가는 프레임보다 이만큼 앞에서 항목 시계 시작

## 한 줄 = {p 프리팹, s 크기(1 = 게임 속 우주선과의 비율), y 중심 높이(세계 px, 음수 = 위, 화면 반높이 135), k 지나가는 프레임(기준점만), set export 덮어쓰기,
## 크기·높이는 일부러 제각각(사람 2026-12-28: 위아래 번갈아는 단조롭다). 가운데(|y| 작음)로 오는 큰 것은 글 없는 구간에만. 작을수록 멀리 = 느리게(_depth).
## kids 딸림 [{p, set}] — set 값 "@main"은 본체 NodePath}. k 없는 줄은 앞뒤 기준점 사이를 같은 간격으로 채운다.
static var LIST: Array[Dictionary] = [
	# 단원 1: 행성·위성·소행성 → 블랙홀·웜홀
	{"p": "Planet_Rocky", "s": 1.25, "y": -95, "k": 260, "kids": [{"p": "Obstacle_NaturalSatellite", "set": {"orbit_target": "@main", "orbit_radius": 84.0}}]},
	{"p": "Planet_Ringed", "s": 0.6, "y": 88},
	{"p": "Planet_Gas", "s": 1.6, "y": 128, "kids": [{"p": "Obstacle_ArtificialSatellite", "set": {"orbit_target": "@main", "orbit_radius": 84.0}}]},
	{"p": "Planet_Volcanic", "s": 0.5, "y": -60},
	{"p": "Planet_Ice", "s": 0.85, "y": -105},
	{"p": "Planet_Toxic", "s": 0.45, "y": 62},
	{"p": "Obstacle_Asteroid", "s": 1.4, "y": -20, "set": {"drift_velocity": Vector2(-6, 2)}},
	{"p": "Obstacle_Debris", "s": 1.2, "y": -78, "set": {"drift_velocity": Vector2(5, -3)}},
	{"p": "BlackHole", "s": 1.5, "y": 108, "k": 750},
	{"p": "WormholeEndpoint", "s": 1.0, "y": -74},
	{"p": "WormholeEndpoint", "s": 0.65, "y": 66, "set": {"portal_tint": Color(1.0, 0.75, 0.35)}},
	# 단원 2~3: 펄서·반사판·정거장 → 서리·화염
	{"p": "Pulsar", "s": 0.8, "y": -92, "k": 1150},
	{"p": "Reflector", "s": 1.3, "y": 20, "set": {"rotation_degrees": 30.0}},
	{"p": "ChargeStation", "s": 0.8, "y": -70},
	# 단원 4~11: 자기장·가스 → 태양·요정·플라즈마 → 은하수 길·지자기 → 바람·FRB → 제트·TGF → 마그네타·렌즈
	{"p": "Planet_Blaze", "s": 1.3, "y": 118},
	{"p": "Planet_Frost", "s": 0.9, "y": -98, "k": 1500},
	{"p": "Planet_Magnet", "s": 0.6, "y": 84},
	{"p": "GasCloud", "s": 1.3, "y": -140, "set": {"radius": 70.0}},
	{"p": "Planet_Sprite", "s": 0.8, "y": -88},
	{"p": "Sun", "s": 1.2, "y": 5},
	{"p": "PlasmaStorm", "s": 1.0, "y": 84},
	{"p": "MilkyWay", "s": 1.3, "y": -10, "set": {"points": PackedVector2Array([Vector2(-110, 0), Vector2(0, -30), Vector2(110, 0)])}},
	{"p": "WindBelt", "s": 0.7, "y": 72, "set": {"size": Vector2(220, 70)}},
	{"p": "Planet_Frb", "s": 0.7, "y": -84},
	{"p": "GeoStorm", "s": 1.3, "y": 112, "set": {"radius": 70.0}},
	{"p": "GravLens", "s": 1.2, "y": -100, "set": {"radii": Vector2(90, 60), "shift": Vector2(0, -30)}},
	{"p": "Planet_JetBlue", "s": 0.6, "y": -70},
	{"p": "Planet_JetGiant", "s": 1.1, "y": -112},
	{"p": "Planet_JetTgf", "s": 0.5, "y": 82},
	{"p": "Planet_Magnetar", "s": 0.8, "y": -64},
	# 단원 12~15: 외계 문명
	{"p": "Turret_Laser", "s": 1.5, "y": 84, "k": 3300, "set": {"aim_deg": 150.0, "reach": 180.0}},
	{"p": "Turret_Shell", "s": 0.8, "y": -76, "set": {"aim_deg": -45.0, "reach": 180.0}},
	{"p": "CreditsThanks", "s": 1.0, "y": 0},  # 구조 캡슐 대신: 구조한 생명체들이 고마워하는 장면
	{"p": "Turret_Freeze", "s": 0.9, "y": 78, "set": {"aim_deg": 30.0, "reach": 180.0}},
	{"p": "Ally_Tanker", "s": 1.4, "y": -88, "set": {"aim_deg": 195.0, "reach": 180.0}},
	{"p": "Planet_Rocky", "s": 1.3, "y": 10, "kids": [{"p": "Turret_Gun", "set": {"target": "@main", "aim_deg": 180.0, "reach": 150.0}, "pos": Vector2(170, 0)}]},
	{"p": "Turret_Deploy", "s": 0.9, "y": 80, "set": {"aim_deg": 20.0, "reach": 160.0}, "kids": [{"p": "GeoStorm", "in": true, "name": "Payload", "pos": Vector2(150, 55), "set": {"radius": 60.0, "steady_spin": -1}}]},
	# 단원 16~: 테서랙트 → 강화판
	{"p": "BlackHole_Orange", "s": 1.5, "y": -112, "k": 4500},
	{"p": "Planet_Lava", "s": 0.9, "y": 112},
	{"p": "Planet_Ln2", "s": 0.6, "y": -82},
	{"p": "Reflector_Boost", "s": 1.2, "y": 66, "set": {"rotation_degrees": -30.0}},
	{"p": "Pulsar_Ms", "s": 0.7, "y": -64},
	{"p": "WindBelt_Solar", "s": 1.0, "y": 96, "set": {"size": Vector2(220, 70)}},
	{"p": "BlueGiant", "s": 0.9, "y": -140},
	{"p": "Obstacle_Comet", "s": 0.8, "y": 8, "set": {"drift_velocity": Vector2(-10, 0)}},
	{"p": "BlackHole_Sm", "s": 0.7, "y": 84},
	{"p": "DarkNebula", "s": 1.4, "y": -100},
	{"p": "Planet_FrbRep", "s": 0.5, "y": 62},
	{"p": "GeoStorm_Carrington", "s": 1.3, "y": 118, "set": {"radius": 70.0}},
	{"p": "PlasmaHurricane", "s": 0.7, "y": -80},
	{"p": "Planet_JetBlueStrong", "s": 0.5, "y": -62},
	{"p": "Planet_JetSuper", "s": 1.1, "y": -118},
	{"p": "Planet_TgfStrong", "s": 0.5, "y": 74},
	{"p": "Planet_SpriteGiant", "s": 0.6, "y": -78},
	{"p": "Planet_MagnetarFlare", "s": 0.9, "y": 112},
	{"p": "Planet_Magtail", "s": 0.5, "y": -66},
	{"p": "WormholeEndpoint", "s": 1.4, "y": 84, "set": {"unstable": true}},
	{"p": "Turret_Rapid", "s": 0.8, "y": 96, "set": {"aim_deg": 120.0, "reach": 180.0}},
	{"p": "Planet_Rocky", "s": 0.7, "y": -92, "kids": [{"p": "Turret_GunRev", "set": {"target": "@main", "aim_deg": -10.0, "reach": 150.0}, "pos": Vector2(-167, 30)}]},
	{"p": "Turret_Cryo", "s": 1.4, "y": 88, "set": {"aim_deg": 55.0, "reach": 180.0}},
	{"p": "Turret_Burst", "s": 0.8, "y": -70, "set": {"aim_deg": -135.0, "reach": 180.0}},
	{"p": "Turret_DeployStrong", "s": 1.1, "y": 92, "set": {"aim_deg": 160.0, "reach": 160.0}, "kids": [{"p": "PlasmaStorm", "in": true, "name": "Payload", "pos": Vector2(-150, 55)}]},
	{"p": "EinsteinRing", "s": 1.1, "y": 128},
	# 이중 테서랙트 → 초강화판(150) → 붕괴 블랙홀
	{"p": "BlackHole_Orange", "s": 1.4, "y": -118, "k": 5700, "kids": [{"p": "BlackHole_Orange", "pos": Vector2(160, 0)}]},
	{"p": "Reflector_Hyper", "s": 1.0, "y": 62, "set": {"rotation_degrees": 30.0}},
	{"p": "Obstacle_CometCollapse", "s": 1.4, "y": -50, "set": {"drift_velocity": Vector2(-10, 0)}},
	{"p": "WormholeEndpoint_Collapse", "s": 0.9, "y": 72},
	{"p": "TidalGiant", "s": 0.9, "y": -135},
	{"p": "Planet_MagnetarCollapse", "s": 0.8, "y": 104},
	{"p": "Planet_JetCollapse", "s": 1.2, "y": -108},
	{"p": "PlasmaHurricane_Collapse", "s": 1.4, "y": 122},
	{"p": "WindBelt_Accretion", "s": 0.8, "y": 84, "set": {"size": Vector2(220, 70)}},
	{"p": "Planet_SpriteBlack", "s": 0.7, "y": -84},
	{"p": "CollapseHole", "s": 1.7, "y": 130, "k": 6900},
]

var _items: Array[Node2D] = []   # LIST 줄마다 담는 그릇(위치·배율)
var _pass_f: PackedInt32Array = []
var _base_x: PackedFloat32Array = []  # 지나가는 프레임의 카메라 가운데 x


## view_w = 화면 폭, ship_speed·ship_screen_x·zoom = Credits 비행 상수(지나가는 프레임 → 그 프레임 카메라 가운데 x).
func build(view_w: float, ship_speed: float, ship_screen_x: float, zoom: float) -> void:
	_pass_f = pass_frames()
	for i in LIST.size():
		var e: Dictionary = LIST[i]
		var holder := Node2D.new()
		holder.name = "P%02d_%s" % [i, e["p"]]
		holder.scale = Vector2.ONE * float(e["s"])
		holder.visible = false
		add_child(holder)
		_spawn(holder, e, "Main", null)
		for v in holder.find_children("GravityViz*", "", true, false):
			v.visible = false  # 게임 비율에선 중력 범위 점선 원이 화면보다 커서 글 위를 지나감 — 몸체만 보인다
		holder.position = Vector2(ship_speed * _pass_f[i] + (0.5 - ship_screen_x) * view_w / zoom, float(e["y"]))
		_base_x.append(holder.position.x)
		_items.append(holder)
	# 작은(먼) 것이 뒤에 그려지게.
	var order := _items.duplicate()
	order.sort_custom(func(a: Node2D, b: Node2D) -> bool: return a.scale.x < b.scale.x)
	for i in order.size():
		move_child(order[i], i)


## 깊이감: 카메라에 대해 움직이는 빠르기. 지나가는 프레임(화면 가운데)은 그대로라 글과의 타이밍이 안 바뀐다.
static func _depth(s: float) -> float:
	return clampf(0.55 + 0.45 * s, 0.7, 1.3)


func _spawn(holder: Node2D, e: Dictionary, nm: String, main: Node) -> Node2D:
	var path := ""
	for d in DIRS:
		if ResourceLoader.exists(d + String(e["p"]) + ".tscn"):
			path = d + String(e["p"]) + ".tscn"
	var n: Node2D = preload("res://scenes/ui/CreditsThanks.gd").new() if path == "" else (load(path) as PackedScene).instantiate()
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
	for ch in n.get_children(true):
		if ch.name == "Countdown":
			ch.visible = false  # 발사 카운트다운 숫자는 게임 안내라 크레딧에선 숨김(사람 2026-12-28)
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
		h.position.x = cam_x + (_base_x[i] - cam_x) * _depth(h.scale.x)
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
