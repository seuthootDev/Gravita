extends Node

## 스테이지 효과음(2026-12-13): Audio가 현재 스테이지 씬에 붙인다. 스테이지 상태를 **읽기만** 하고 바뀐 순간에 Audio.sfx를 부른다
## (물리·판정·리플레이에 영향 없음 — sim_mover 그룹 아님, 스테이지 _physics_process 다음에 돈다).
## 실패 종류: 맵 밖·열 = 부드러운 실패, 그 밖(충돌·위험·레이저·코로나·SGR·제트) = 충돌.

const SOFT_FAILS := ["MAP_OUT", "HEAT"]
const SWING_SPEED := 260.0
const SWING_COOLDOWN_F := 180  # 3초에 한 번까지
const WARP_JUMP := 60.0
const REFUEL_GAP_F := 60
## 포대 소리: 우주선 가까이(TURRET_NEAR 안)만, 포대 소리끼리 TURRET_GAP_F에 한 번까지.
const TURRET_NEAR := 500.0
const TURRET_GAP_F := 30
## StageBase 열거값(enum Tess { MAIN1, ROOM, MAIN2 }, enum Shield { NONE, READY, BROKEN, SPENT }).
const TESS_ROOM := 1
const TESS_MAIN2 := 2
const SHIELD_BROKEN := 2
const TURRET_GROUP := "turret"
const CONTACT_GROUP := "ship_contact"
const ABILITY_GROUP := "ability_planet"
const GEO_GROUP := "geo_storm"

var st: Node
var _launched := false
var _star := false
var _freeze := 0
var _seal := 0
var _capsule := 0
var _shield := 0
var _items := 0
var _fuel := -1.0
var _refuel_last := -1000
var _prev_pos := Vector2.INF
var _dist := {}
var _swing_last := -1000
var _phase := -1
var _turret_last := -1000
# 기믹 효과(2026-12-13)
var _reflect_hits := 0
var _riding := false
var _towing := false
var _tgf_until := -1
var _seal_seen := 0
var _jet := 0
var _jet_prev_on := false
var _frb := 0
var _deploy_on := {}
var _wind := 0
var _cloud := 0
var _gun := 0


func _ready() -> void:
	st = get_parent()
	st.stage_launched.connect(func() -> void: Audio.sfx("launch"))
	st.stage_cleared.connect(_on_cleared)
	st.stage_failed.connect(_on_failed)
	st.sign_found.connect(func(_i: int) -> void:
		Audio.thrust(false)
		Audio.sfx("star"))
	st.tess_phase_changed.connect(_on_tess_phase)
	_phase = int(st.tess_phase)
	_items = (st.items as Dictionary).size()
	if _phase != TESS_ROOM:
		Audio.play_music(Audio.stage_music_key(str(st.stage_id)))


func _on_cleared(_star_got: bool, _ratio: float) -> void:
	Audio.thrust(false)
	Audio.sfx("clear")


func _on_failed(reason: String) -> void:
	Audio.thrust(false)
	Audio.sfx("fail_soft" if SOFT_FAILS.has(reason) else "crash")


func _on_tess_phase(ph: int) -> void:
	if ph == _phase:
		return
	if ph == TESS_ROOM:
		Audio.sfx("tess_in")
		if Audio.stage_music_key(str(st.stage_id)) != "final":  # 150은 방에서도 한 곡이 이어진다
			Audio.play_music("tess")
	elif ph != TESS_ROOM and _phase == TESS_ROOM:  # T157: 이중 MAIN2(phase = MAIN1)로 나올 때도
		Audio.sfx("tess_out")
		Audio.play_music(Audio.stage_music_key(str(st.stage_id)))
	_phase = ph
	_prev_pos = Vector2.INF


func _physics_process(_delta: float) -> void:
	var it := (st.items as Dictionary).size()
	if it != _items:
		_items = it
		Audio.sfx("item")
	if not st.launched or st.finished:
		if st.finished:
			Audio.thrust(false)
			Audio.zones_off()
		return
	var f: int = st.frame
	var ship: Node2D = st.ship
	# 추진: 이번 프레임에 연료를 쓰며 밀었는가(StageBase가 남기는 flight_burn).
	var burn: PackedByteArray = st.flight_burn
	Audio.thrust(burn.size() > 0 and burn[-1] == 1)
	if st.star_collected and not _star:
		Audio.sfx("star")
	_star = st.star_collected
	_hit("freeze_hits", "_freeze", "freeze")
	_hit("seal_hits", "_seal", "seal")
	_hit("capsule_hits", "_capsule", "refuel")
	var sh: int = st.shield_state
	if sh != _shield and sh == SHIELD_BROKEN:
		Audio.sfx("shield")
	_shield = sh
	_check_refuel(f, ship)
	_check_warp(ship)
	_check_swing(f, ship)
	_check_turrets(f, ship)
	_check_gimmicks(f, ship)


func _hit(field: String, mine: String, key: String) -> void:
	var v: int = st.get(field)
	if v > int(get(mine)):
		Audio.sfx(key)
	set(mine, v)


## 급유(정거장·요정): 연료가 늘기 시작한 순간(잠깐 쉬었다 다시 늘면 다시).
func _check_refuel(f: int, ship: Node) -> void:
	var fuel: float = ship.fuel_remaining
	if _fuel >= 0.0 and fuel > _fuel + 0.0001:
		if f - _refuel_last > REFUEL_GAP_F:
			Audio.sfx("refuel")
		_refuel_last = f
	_fuel = fuel


## 웜홀: 한 프레임에 크게 순간 이동(테서랙트 층 이동은 _on_tess_phase가 따로).
func _check_warp(ship: Node2D) -> void:
	var p := ship.global_position
	if _prev_pos != Vector2.INF and p.distance_to(_prev_pos) > WARP_JUMP and ship.get("riding") == null:
		Audio.sfx("wormhole")
	_prev_pos = p


## 스윙바이: 중력 천체에 가까이(몸체 반지름 × 3 + 40 안) 빠르게 다가갔다 멀어지기 시작한 순간.
func _check_swing(f: int, ship: Node2D) -> void:
	var p := ship.global_position
	var fast: bool = (ship.get("velocity") as Vector2).length() > SWING_SPEED
	for g in get_tree().get_nodes_in_group(Gravity.GROUP):
		var n := g as Node2D
		if n == null or not n.is_visible_in_tree():
			continue
		var d := p.distance_to(n.global_position)
		var prev: float = _dist.get(n, INF)
		_dist[n] = d
		var r := float(n.get("body_radius")) if n.get("body_radius") != null else 24.0
		if fast and d > prev and prev < r * 2.5 + 30.0 and f - _swing_last > SWING_COOLDOWN_F:
			_swing_last = f
			Audio.sfx("swingby")


## 포대: 레이저가 켜지는 순간·탄이 나가는 순간(피날레 중엔 쏘지 않는다). 아군이 막은 레이저 = 보호막 소리.
func _check_turrets(f: int, ship: Node2D) -> void:
	if st.finale_active:
		return
	for t in get_tree().get_nodes_in_group(TURRET_GROUP):
		if not t.fires():
			continue
		var a: int = t.age(f)
		if (t as Node2D).global_position.distance_to(ship.global_position) > TURRET_NEAR or f - _turret_last < TURRET_GAP_F:
			continue
		if t.is_laser():
			if t.laser_starts(a):
				Audio.sfx("laser")
				_turret_last = f
		elif not t.is_tanker() and a == BodyClass.SHELL_WARN_F:
			Audio.sfx("shell")
			_turret_last = f


## 기믹 효과음(2026-12-13 사람 선택): 반사판·은하수 길·구조 캡슐·TGF·제트·FRB·설치탄(한 번) + 영역 반복(자기장·바람·서리·화염·구름·중력건).
func _check_gimmicks(f: int, ship: Node2D) -> void:
	var hits := 0
	for c in get_tree().get_nodes_in_group(CONTACT_GROUP):
		if c.has_method("endpoints"):
			hits += int(c.get("hits"))
	if hits > _reflect_hits:
		Audio.sfx("reflect")
	_reflect_hits = hits
	var riding: bool = ship.get("riding") != null
	if riding != _riding:
		Audio.sfx("road_in" if riding else "road_out")
	_riding = riding
	var tow: bool = st.towing != null
	if tow and not _towing:
		Audio.sfx("capsule")
	_towing = tow
	# TGF: 잠김 끝이 늘었는데 봉인탄에 맞은 게 아니면 섬광.
	var lock: int = st.tgf_lock_until
	var seals: int = st.seal_hits
	if lock > _tgf_until and seals == _seal_seen and lock > f:
		Audio.sfx("tgf")
	_tgf_until = lock
	_seal_seen = seals
	var jf: int = st.jet_frames
	var jet_on := jf > _jet
	if jet_on and not _jet_prev_on:
		Audio.sfx("jet")
	_jet_prev_on = jet_on
	_jet = jf
	var fp: int = st.frb_pushes
	if fp > _frb:
		Audio.sfx("frb")
	_frb = fp
	for t in get_tree().get_nodes_in_group(TURRET_GROUP):
		if t.is_deployer():
			var on: bool = t.deploy_on(f)
			if on and not bool(_deploy_on.get(t, false)):
				Audio.sfx("deploy")
			_deploy_on[t] = on
	# 영역(안에 있는 동안). 길 위에서는 능력 영역이 꺼진다(StageBase와 같음).
	var pos := ship.global_position
	var frost := false
	var hot := false
	var mag := false
	if not riding:
		for pl in get_tree().get_nodes_in_group(ABILITY_GROUP):
			if not pl.in_zone(pos):
				continue
			if pl.is_ice():
				frost = true
			elif pl.is_fire():
				hot = true
			elif pl.is_magnetar():
				mag = true
			elif not (pl.is_sprite() or pl.is_wind() or pl.is_frb() or pl.is_blue() or pl.is_giant() or pl.is_tgf()):
				mag = true
		for c in get_tree().get_nodes_in_group("cryo_frost"):  # T151a
			if not st.finale_active and c.in_zone(pos, f):
				frost = true
		for g in get_tree().get_nodes_in_group(GEO_GROUP):
			if g.in_zone(pos):
				mag = true
	Audio.zone("mag", 1.0 if mag else 0.0)
	Audio.zone("frost", 1.0 if frost else 0.0)
	var heat: float = st.heat
	Audio.zone("heat", clampf(0.35 + heat, 0.0, 1.0) if hot else (heat * 0.6 if heat > 0.05 else 0.0))
	var w: int = st.wind_frames
	Audio.zone("wind", 1.0 if w > _wind else 0.0)
	_wind = w
	var cl: int = st.cloud_frames
	Audio.zone("cloud", 1.0 if cl > _cloud else 0.0)
	_cloud = cl
	var gn: int = st.gun_frames
	Audio.zone("gun", 1.0 if gn > _gun else 0.0)
	_gun = gn
