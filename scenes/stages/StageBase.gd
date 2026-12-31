extends Node2D

## 모든 스테이지의 루트. 결정적 시뮬레이션 루프의 주인이다.
## 준비 단계(launched=false)에서 시작한다: 세계(frame, sim_time, sim_mover)는 돌고 우주선은 멈춰 있다.
## 프레임 순서: (리플레이면 launch_frame에 launch()) → 입력 → sim_mover.sim_tick(sim_time)
##   → [출발 후에만] gravity_source 합산 → ship.sim_step → 맵 밖 검사 → frame++.
## 충돌·Goal은 Area2D 시그널(물리 서버 스텝 뒤)로 game_over()/win()에 들어온다. 출발 전에는 무시한다.

signal stage_cleared(star: bool, fuel_ratio: float)
signal stage_failed(reason: String)
signal stage_launched
## 황도 12궁(core/Zodiac.gd): 별자리를 처음 찾음. 판은 여기서 끝난다(실패도 클리어도 아님) — HUD가 연출 뒤 카드를 띄운다.
signal sign_found(index: int)
## 피날레 구간(T85) 진입 = WIN 확정 프레임(기록은 이때). stage_cleared는 연출이 끝난 뒤에 온다.
signal finale_started

const DT := 1.0 / 60.0
## ship_contact(ship, frame)를 가진 노드 그룹(T23). 출발 뒤 ship.sim_step 바로 다음, 맵 밖 검사 전에 부른다.
const CONTACT_GROUP := "ship_contact"
## 은하수 길 위에서도 부르는 접촉 오브젝트(T96w: 충전 정거장만). 길 위 프레임은 CONTACT_GROUP 대신 이 그룹만 부른다.
const RIDE_CONTACT_GROUP := "ride_contact"
## 능력 행성 그룹(T30, AbilityPlanet.GROUP). 출발 뒤 ship_contact 다음에 _apply_abilities()가 본다.
const ABILITY_GROUP := "ability_planet"
## 가스 구름 그룹(T42, GasCloud.GROUP). _apply_abilities()가 hides()로 우주선을 숨긴다.
const CLOUD_GROUP := "gas_cloud"
## T65 지자기 폭풍(GeoStorm.gd): 자기장과 같은 회전, 방향이 박자로 뒤집힌다.
const GEO_GROUP := "geo_storm"
## T141b 플라즈마 허리케인(PlasmaHurricane.gd): 바깥 회전 고리 = 자기장과 같은 회전(세기 × HURR_MULT).
const HURR_GROUP := "hurricane"
## T74 직선 바람 띠(WindBelt.gd). 바람 능력 행성(AbilityPlanet WIND)과 함께 _wind_accel()이 본다.
const WIND_GROUP := "wind_belt"
## 중력원이 아니어도 아이템을 걸 수 있는 노드(T42 가스 구름, GasCloud.ITEM_GROUP).
const ITEM_TARGET_GROUP := "item_target"
## 우주선 아이템(T56). 연료 1.5배 = 탱크 최대치(시작 연료·급유 상한·급유량) × FUEL_BOOST.
const FUEL_BOOST := 1.5
## 보호막이 막는 실패 사유. 블랙홀·맵 밖·과열은 막지 않는다(설계 1절).
## T58: 태양 코로나(CORONA)·플라즈마 폭풍(STORM)도 막는다.
## T80: 자이언트 제트 빔(JET)도 막는다(TGF 잠김은 실패가 아니라 막을 것이 없다).
## T110a: 레이저 포대 빔(LASER)도 막는다. 포대 몸체는 HAZARD.
## T141a: 혜성 꼬리(COMET)·강착원반 고리(DISK)도 막는다(SGR·JET과 같은 띠 위험). 코어(BLACK_HOLE)는 그대로 못 막음.
const SHIELD_BLOCKS := ["PLANET_COLLISION", "MOON_COLLISION", "HAZARD", "PULSAR_COLLISION", "CORONA", "STORM", "JET", "SGR", "LASER", "COMET", "DISK", "FLARE"]
## 강화판 C 그룹(T141a): 혜성 꼬리·초대질량 강착원반 고리 = _apply_hazards(적분 뒤, 포대 다음).
const COMET_GROUP := "comet"
const SMBH_GROUP := "smbh"
## 붕괴 블랙홀(T161a, CollapseHole.gd): sim_tick 뒤 _apply_collapse가 상태·삼킴, _apply_hazards 끝이 지평선(BLACK_HOLE)·시간 초과(COLLAPSE).
const COLLAPSE_GROUP := "collapse"
## T161b: 중력원이 아닌 초강화판(초가속 반사판 등)도 삼킴 — 이 그룹 + collapse_body()가 있으면 _apply_collapse가 Gravity 그룹과 함께 본다.
const COLLAPSE_PREY_GROUP := "collapse_prey"
const WHITEOUT_SCRIPT := preload("res://scenes/ui/Whiteout.gd")
## 적 포대 그룹(T110a, Turret.gd): 봉인탄 = _apply_shells(프레임 시작 위치), 레이저·몸체 = _apply_hazards.
const TURRET_GROUP := "turret"
## 극저온 서리 영역 그룹(T151a, CryoFrost.gd): 맞은 순간 _apply_shells가 만들고 _apply_abilities가 얼음처럼 감속한다.
const CRYO_GROUP := "cryo_frost"
const CRYO_FROST := preload("res://scenes/objects/space_objects/CryoFrost.gd")
## 태양 그룹(T58, Sun.GROUP). _apply_hazards()가 코로나 겹침을 본다.
const SUN_GROUP := "sun"
## 보호막이 깨진 뒤, 막는 위험물과 마지막으로 겹친 프레임에서 이만큼(0.5초) 더 무적(통과 방식). 시뮬 sim13 SHIELD_GRACE.
const SHIELD_GRACE := 30
enum Shield { NONE, READY, BROKEN, SPENT }

@export var stage_id := ""
@export var display_name := ""
@export var fuel_seconds := 10.0
## 맵 밖 판정 기준. 실제 판정은 bounds_margin만큼 넓힌 사각형 밖.
@export var world_bounds := Rect2(0, 0, 2304, 648)
@export var bounds_margin := 160.0
## [start, end, start, end, ...] 물리 프레임(start 포함, end 제외).
@export var solution_thrust := PackedInt32Array()
## 해법의 출발 프레임. 리플레이는 이 프레임에 자동 출발한다. 추진 프레임은 스테이지 로드부터 센 절대 프레임이다.
@export var launch_frame := 0
## 별 해법(Stage 11~, T22): 별을 먹고 Goal에 가는 입력. 비어 있으면 solution_thrust가 별도 먹는다(Stage 1~10).
## 게임 플레이에는 쓰이지 않는다. ReplayRunner가 solution_thrust·launch_frame 자리에 넣어 돌린다.
@export var star_solution_thrust := PackedInt32Array()
@export var star_launch_frame := 0
## 우주선 속도 상한. Stage 1~5는 410(T13c). 블랙홀 가속 스테이지에서만 올린다.
@export var max_speed := 410.0
## 초강화 테마(150, 사람 2026-12-31): 모든 중력장 링을 붕괴 주황으로(보이기만, 반경·굵기는 등급 그대로).
@export var collapse_theme := false
## 아이템 해법(T56, 선택): 아이템 지름길 스테이지가 아이템을 걸고 WIN하는 입력. items = {노드 경로 또는 "@우주선 아이템": 아이템 id}.
## 게임 플레이에는 쓰이지 않는다. ReplayRunner가 `<id> ITEM` 줄로 돌린다.
@export var item_solution_thrust := PackedInt32Array()
@export var item_launch_frame := 0
@export var item_solution_items := {}
## T126a 테서랙트(스테이지 직속 자식 TesseractRoom이 있을 때만): 본 맵 1 + 방 입력 {"launch_frame": int, "thrust": [A,B,…]}
## (프레임 = 스테이지 시작부터). solution_thrust·launch_frame·별·아이템 해법은 본 맵 2(MAIN2 시작 = frame 0부터).
@export var tess_solution := {}
## 탱크 1(본 맵 1 + 방) 연료 초. 본 맵 2는 fuel_seconds로 다시 가득.
@export var tess_fuel_seconds := 5.0
## 맞는 포인트 번호(ReplayRunner가 해법이 이 포인트에 닿는지 본다).
@export var tess_answer := 0
## 0 이상이면 _ready에서 바로 본 맵 2(그 포인트)로(ReplayRunner `WRONGk`·테스트). 게임 플레이는 -1.
## T157 이중 테서랙트는 조합 번호(a × 방 B 포인트 수 + b) — MAIN2(a) → MAIN3(b)로 바로.
@export var force_point := -1
## T157 이중 테서랙트(TesseractRoom 둘, room_id 0·1): MAIN2(중간 본 맵) + 방 B 입력(frame = MAIN2 시작부터)·맞는 방 B 포인트·탱크 2 연료(−1 = 탱크 1과 같음).
@export var tess_solution_b := {}
@export var tess_answer_b := 0
@export var tess_fuel_seconds_b := -1.0

@onready var ship: CharacterBody2D = $Ship
@onready var goal: Area2D = $Goal

var sim_time := 0.0
var frame := 0
var finished := false
var launched := false
## 비행 중 StarPickup에 닿았는가. 먹은 채로 Goal에 닿아야 별이 기록된다.
var star_collected := false
var input: ThrustInput = ThrustInput.keyboard()
## 이번 시도 기록(T15d, HUD 표시용. 시뮬에 영향 없음).
## 출발한 프레임(-1 = 아직), 연료가 실제로 탄 구간 [start, end) 프레임(절대), 최고 속력.
var launched_at_frame := -1
var thrust_spans: Array[Vector2i] = []
var peak_speed := 0.0
## 이 판에 건 아이템 {스테이지 루트 기준 노드 경로: 아이템 id}(T19). 보통은 _ready에서 GameState가 채운다.
## 리플레이 모드에서는 GameState를 읽지 않는다(해법은 아이템 없이 돈다). 아이템 테스트는 add_child 전에 직접 넣는다.
var items := {}
var _item_mult := {}  # 중력원 노드 -> 배율
var _ability_off_nodes := []  # 능력 무효 아이템이 끈 능력 행성(T36)
## 화염 행성 열(T30, 0~1). 스테이지에 게이지 하나. 1이 되면 HEAT 실패. 화염 행성이 없으면 늘 0.
var heat := 0.0
var _heat_on := false
## 출발 뒤 우주선이 가스 구름에 숨은 물리 프레임 수(T42, ReplayRunner OBJ 검사용. 시뮬 sim12 `cloud_f`).
var cloud_frames := 0
## 중력 렌즈(T97, GravLens.GROUP): 보이기만. 렌즈가 있을 때만 출발 뒤
## 그림이 어긋난 프레임(weight > 0)·다 어긋난 프레임(weight = 1)을 센다(ReplayRunner OBJ 검사용).
const LENS_GROUP := "grav_lens"
var _lenses: Array = []
## 결과 궤적(T107, 모든 스테이지): 출발 뒤 결과까지 물리 프레임마다 실제 위치. 결과·실패 패널의 HUD ResultTrail이 그린다(보이기만).
var flight_trail := PackedVector2Array()
## flight_trail와 같은 길이: 그 점까지 오는 프레임에 연료가 탔으면 1(T107b, 결과 궤적 추진 구간 색).
var flight_burn := PackedByteArray()
## 결과 패널에 렌즈 "보였던 길"(금색 점선)도 그린다 — 렌즈 튜토리얼(56·57)만 켠다(2026-12-11 사람 결정).
@export var lens_result_paths := false
var lens_frames := 0
var lens_full_frames := 0
## 아인슈타인 링(T151b): 우주선 상이 둘이던 출발 뒤 프레임 수.
var ring_frames := 0
## 출발 뒤 붉은 요정 영역 안에 있던 물리 프레임 수(T58, 테스트용. 시뮬 sim14 `sprite_f`).
var sprite_frames := 0
## 출발 뒤 바람(직선 띠·원형 고리)을 받은 물리 프레임 수(T74, 테스트용. 시뮬 sim17 `wind_f`).
var wind_frames := 0
## 출발 뒤 전파 돌풍 파면에 밀린 횟수(T76a, 테스트용. 시뮬 sim18 `frb_n`).
var frb_pushes := 0
## 직전 물리 프레임 시작의 우주선 위치(T76a 파면 지남 판정). launch()에서 초기화.
var _frb_prev := Vector2.ZERO
## 출발 뒤 블루 제트 빔 안에 있던 물리 프레임 수(T80, 테스트용. 시뮬 sim19 `jet_f`).
var jet_frames := 0
## TGF 추진 잠김(T80): frame < tgf_lock_until 이면 추진 무시. 잠긴 물리 프레임 수(테스트용, 시뮬 sim19 `lock_f`).
var tgf_lock_until := -1
var tgf_locked_frames := 0
## T110a 봉인탄에 맞아 잠긴 횟수(보호막이 막은 것 제외, 테스트용. 시뮬 sim28 `seal_n`).
var seal_hits := 0
## T110b 빙결탄: frame < freeze_until 이면 이동 단계 전체를 건너뜀(우주선 멈춤, 세계는 돎). 테스트용 카운터(시뮬 sim29 frz_n·frz_f·cap_n).
var freeze_until := -1
var freeze_hits := 0
var frozen_frames := 0
var capsule_hits := 0
## T118a 구조 캡슐: 끄는 캡슐(없으면 null), 잡은 프레임, 끄는 채 WIN했는가. 시뮬 sim30 tow_f·resc.
var towing: Node2D = null
var tow_frame := -1
var rescued := false
## T118a 중력건 효과 중 평소 중력 프레임 수(테스트용, 시뮬 sim30 gun_f). _guns = 중력건 포대.
var gun_frames := 0
var _guns: Array = []
const RESCUE_GROUP := "rescue_capsule"
## T91: 마그네타 영역 안 프레임 수(마그네타마다 셈, 시뮬 sim20 mgr_f, 테스트용).
var mgr_frames := 0
## 출발 뒤 서리·열 상쇄(T96j) 프레임 수(테스트용. 시뮬 sim25 `steam_f`).
var steam_frames := 0
## 보호막(T56): READY = 걸림, BROKEN = 첫 충돌에서 깨져 통과 중, SPENT = 다 씀. 깨진 프레임은 효과·테스트용.
var shield_state := Shield.NONE
var shield_break_frame := -1
var _shield_last_in := -1
## 외계 친구(core/Skins.gd "pet", 구조 6마리부터): 한 판(테서랙트는 전체)에 성공 한 번, 종류마다 한 번만 굴린다.
## 씨앗 = 스테이지 + 시도 횟수(같은 판 = 같은 결과). 리플레이 입력·리플레이 모드에는 없다.
const PET_FUEL := 0.15
const PET_BLOCKS := ["LASER", "STORM", "SGR", "COMET", "HAZARD", "MOON_COLLISION"]
var pet_id := ""
var pet: Node2D = null
var pet_fueled := false
var _pet_done := false
var _pet_rolled := {}
var _heat_guard_until := -1  # 이 프레임 전까지 과열을 버틴다(_pet_cools)
var _pet_shield := false  # 지금 깨진 보호막이 친구 것인가(PET_BLOCKS만 막음)
var _shield_areas: Array[Area2D] = []
## 플레이 기록(T38): 아직 GameState에 넘기지 않은, 이 씬에 머문 물리 프레임 수(준비 단계·결과 뒤 포함).
var _stay_frames := 0
## 피날레 구간(T85, 선택): 스테이지 직속 자식 FinaleZone. ride(T96g) = 진입 뒤 속도 상한만 풀린 평소 구간, 경로 모드 = 진입에서 WIN 확정 + 연출.
## T91: 이번 프레임 시작 위치(SGR 링이 한 프레임 사이에 우주선을 넘어갔는지 본다).
var _frame_pos := Vector2.ZERO
var finale: Node2D = null
var finale_active := false
var _finale_age := 0
var _finale_s := 0.0
var _finale_speed := 0.0
var _finale_done := false
var _done_age_mark := 0
## 진짜 물리 피날레(ride): 진입 프레임, Goal 도착 여부(테스트용). 도착 = 평소 Goal 판정(Reach Area).
var _finale_enter_frame := -1
var finale_arrived := false
## T161a 붕괴: 삼켜진 노드 → [삼킨 frame, 처음 자리, 처음 scale, 블랙홀 자리]. 첫 삼킴 frame(테스트 OBJ), 흰 번짐 층.
var _swallowed := {}
var collapse_swallow_frame := -1
## INBOX 2026-12-28 01:20 ① 피날레 끌림(그림만): 끌리는 노드 → [시작 frame, 처음 자리, 처음 scale, 그룹, Area, 블랙홀까지 거리].
## 끌림 시작 = 물리에서 뗌(_detach) — 우주선이 그 천체 영향 밖이고 다시 닿지 않을 때만 시작해서 우주선 길은 그대로.
var _pulled := {}
var _pull_cands: Array = []  # [노드, finale_path 순번(-1 = 피날레 요소 아님)] — 피날레 첫 프레임에 모음
var _pull_touched := {}  # 우주선이 닿은 피날레 요소 순번
var _pull_collected := false
var _pull_last := -1000
const PULL_GAP := 10  # 끌림 시작 사이 최소 frame(한꺼번에 떨어지지 않게)
var collapse_pull_on := true  # 시험 비교용(끄면 고치기 전과 같음)
const PULL_REACH := 1.25  # 블랙홀 중력 반경 × 이 값이 천체에 닿으면 끌림 후보(가까운 것부터)
const PULL_SHIP_CLEAR := 60.0  # 우주선 ↔ 천체 영향 범위 여유
const PULL_LINE_CLEAR := 160.0  # 우주선 ↔ 천체→블랙홀 직선 여유(떨어지는 길이 우주선을 덮지 않게)
const PULL_TOUCH := 140.0  # 우주선이 이 거리 안에 들면 그 피날레 요소에 "닿음"
## INBOX 2026-12-28 02:40 피날레 끝 몸체 급격히 커짐(그림만): 커지기 시작한 frame(-1 = 아직), 우주선·Goal과 남길 여유.
var _surge_start := -1
const SURGE_SHIP_GAP := 120.0  # 보이는 그림(원반 포함) 끝 ↔ 우주선 중심
const SURGE_GOAL_GAP := 60.0  # 보이는 그림 끝 ↔ Goal 중심
var _whiteout: CanvasLayer = null
var zodiac: Node2D = null  # 이 스테이지의 별자리(없으면 null)
var _finale_result := [false, 0.0]  # [별, 연료 비율] — 진입 순간 값
## T126a 테서랙트 층. tess_room == null이면 늘 MAIN2 취급(옛 스테이지는 한 줄도 다르게 돌지 않는다).
enum Tess { MAIN1, ROOM, MAIN2 }
signal tess_phase_changed(phase: int)
var tess_room: Node2D = null  # 지금 문이 열린 방(T157 이중: MAIN1·방 A = 방 A, MAIN2·방 B·MAIN3 = 방 B)
var tess_rooms: Array = []  # T157: room_id 순 방 전부(단일 = 하나)
var tess_phase := Tess.MAIN2
## T157 층 번호: 단일 0 MAIN1 · 1 방 · 2 MAIN2, 이중 0 MAIN1 · 1 방 A · 2 MAIN2 · 3 방 B · 4 MAIN3. 이중의 MAIN2는 tess_phase = MAIN1(문 열린 본 맵).
var tess_layer := 0
## 닿은 포인트 번호(-1 = 아직). 이중이면 tess_point = 방 A, tess_point_b = 방 B.
var tess_point := -1
var tess_point_b := -1
var _tess_elements := {}  # room_id -> {포인트 번호 -> [[요소 노드, 원래 부모], …]} (T127e: 노드 여럿, T157: 방마다)
var _tess_outlines := {}  # room_id -> [윤곽 노드]
var _tess_items := {}  # 리플레이만: 본 맵 1·방 동안 맡아 둔 건 아이템(본 맵 2 준비 단계에 돌려줌)
## INBOX 2026-12-17: 본 맵 1 출발 때 걸려 있던 아이템(경로 -> id). 본 맵 2에서 풀거나 바꿀 수 없다(본 맵 1에서 쓴 것은 클리어 때 소모).
var _tess_locked := {}
var _ship_start_pos := Vector2.ZERO
var _ship_start_rot := 0.0


func _ready() -> void:
	add_to_group("stage")
	Audio.attach_stage(self)  # 효과음 듣개(읽기만 함, 물리와 무관)
	if GameState.replay_mode:
		input = ThrustInput.replay(solution_thrust, launch_frame)
	if stage_id != "":
		GameState.current_stage_id = stage_id
	ship.max_speed = max_speed
	ship.hold()
	if not GameState.replay_mode and stage_id != "":
		items = GameState.armed_items(stage_id)
	for t in get_tree().get_nodes_in_group(TURRET_GROUP):
		if t.is_gun():
			_guns.append(t)
	_rebuild_item_mult()
	_apply_ship_items()
	if input.mode != ThrustInput.Mode.REPLAY:
		set_pet(GameState.skin("pet"))
	_heat_on = has_heat_planet()
	_lenses = get_tree().get_nodes_in_group(LENS_GROUP)
	SteamVeil.attach_all(self)
	if collapse_theme:
		_orange_fields(self, true)
	for c in get_children():
		if c.is_in_group("finale_zone"):
			finale = c
		if c.has_method("is_tesseract_room"):
			tess_rooms.append(c)
	if not tess_rooms.is_empty():
		tess_rooms.sort_custom(func(a, b): return a.room_id < b.room_id)
		tess_room = tess_rooms[0]
	_ship_start_pos = ship.global_position
	_ship_start_rot = ship.rotation
	if tess_room != null:
		_setup_tesseract()
	# Goal은 우주선 몸(선체)이 아니라 Reach Area를 본다(T15c: 선체만 줄이고 유리한 판정은 그대로).
	goal.collision_mask = BodyClass.REACH_LAYER
	goal.area_entered.connect(_on_goal_area_entered)
	_fit_goal_sprite()
	_setup_camera_limits()
	var zi := GameState.Zodiac.index_of(stage_id)
	if zi >= 0:
		zodiac = Node2D.new()
		zodiac.set_script(preload("res://scenes/objects/space_objects/ZodiacSpot.gd"))
		add_child(zodiac)
		zodiac.setup(zi, GameState.has_sign(stage_id))
	if tess_room != null and force_point >= 0:
		if is_double_tess():
			var nb: int = tess_rooms[1].points().size()
			_start_mid(force_point / nb)
			_start_main2(force_point % nb)
		else:
			_start_main2(force_point)


# --- 테서랙트(T126a) ---------------------------------------------------------

## 본 맵 1 준비: 오렌지 요소를 트리에서 빼고(그룹·물리 없음) 자리에 윤곽만, 탱크 1 연료, 본 맵 1 입력.
## 아이템(INBOX 2026-12-17): 사람 플레이는 본 맵 1부터 건다. 리플레이는 저장 해법대로 본 맵 2부터(맡아 둠).
func _setup_tesseract() -> void:
	tess_phase = Tess.MAIN1
	tess_layer = 0
	for room in tess_rooms:
		var by_point := {}
		var outs := []
		for p in room.points():
			var pairs := []
			for path in p.element_paths():
				var el := p.get_node(path) as Node2D
				var parent := el.get_parent()
				pairs.append([el, parent])
				parent.remove_child(el)
				# 웜홀 연결 점선(a_path)처럼 몸 없는 장식은 윤곽을 그리지 않는다(T127e).
				if el.get("a_path") == null:
					var o: Node2D = preload("res://scenes/objects/space_objects/TessOutline.gd").for_element(el, p.index)
					if room.strong and not room.hyper:
						o.modulate = BodyClass.TESS_STRONG_TINT  # T145c 강화 테서랙트(T161d 초강화는 주황 그대로)
					add_child(o)
					outs.append(o)
			by_point[p.index] = pairs
		_tess_elements[room.room_id] = by_point
		_tess_outlines[room.room_id] = outs
	# 달의 그림자(사람 2026-12-17): 방 안 달을 주황 블랙홀 둘레에 같은 각도로 비춘다(그림만). T157: 블랙홀마다 짝 방(room_id).
	for h in get_tree().get_nodes_in_group("orange_hole"):
		var room := _tess_room_by_id(h.room_id)
		preload("res://scenes/objects/space_objects/MoonEcho.gd").attach(h, room.rect(), self)
		if room.hyper:
			h.make_hyper()  # T161d 초강화 이중 테서랙트
		elif room.strong:
			h.make_strong()
		# INBOX 2026-12-27 15:22: 이중 테서랙트 방 순서 자유 — 층 1부터 문 A·B 둘 다 열림(make_dormant 없음).
	if GameState.replay_mode:
		_tess_items = items
		items = {}
		_rebuild_item_mult()
	_apply_ship_items()  # 본 맵 1 탱크 = tess_fuel_seconds(연료 1.5배도 그 기준)
	if GameState.replay_mode:
		input = ThrustInput.replay(PackedInt32Array(tess_solution.get("thrust", [])), int(tess_solution.get("launch_frame", 0)))


## T157 이중 테서랙트인가(방 둘).
func is_double_tess() -> bool:
	return tess_rooms.size() > 1


func _tess_room_by_id(id: int) -> Node2D:
	for r in tess_rooms:
		if r.room_id == id:
			return r
	return tess_room


## T157 층 수(HUD): 단일 3, 이중 5. 스테이지 _ready 전에도 자식을 센다.
func tess_layer_count() -> int:
	var n := 0
	for c in get_children():
		if c.has_method("is_tesseract_room"):
			n += 1
	return 3 if n <= 1 else 5


## T157 조합 번호(ReplayRunner): 단일 = 포인트 번호, 이중 = a × 방 B 포인트 수 + b.
func tess_combo_count() -> int:
	if is_double_tess():
		return tess_rooms[0].points().size() * tess_rooms[1].points().size()
	return tess_rooms[0].points().size() if not tess_rooms.is_empty() else 0


func tess_answer_combo() -> int:
	if is_double_tess():
		return tess_answer * tess_rooms[1].points().size() + tess_answer_b
	return tess_answer


## 닿은 조합(-1 = 다 못 닿음).
func tess_combo() -> int:
	if is_double_tess():
		if tess_point < 0 or tess_point_b < 0:
			return -1
		return tess_point * tess_rooms[1].points().size() + tess_point_b
	return tess_point


## 테서랙트 스테이지인가(HUD가 스테이지 _ready 전에 부르므로 자식을 본다).
func has_tesseract() -> bool:
	for c in get_children():
		if c.has_method("is_tesseract_room"):
			return true
	return false


## 층마다 맵 밖 판정 사각형(방 = room_bounds, 그 밖 = world_bounds).
func _layer_rect() -> Rect2:
	return tess_room.rect() if tess_room != null and tess_phase == Tess.ROOM else world_bounds


## 본 맵 1 코어 → 방, 방 포인트 → 본 맵 2. 넘어가면 true(이번 프레임의 능력·위험 판정은 건너뜀). 적분·접촉 뒤에 부른다.
func _tess_step() -> bool:
	var pos := ship.global_position
	if tess_phase == Tess.MAIN1:
		for h in get_tree().get_nodes_in_group("orange_hole"):
			if h.core_hits(pos):
				if tess_layer == 0:
					tess_room = _tess_room_by_id(h.room_id)  # INBOX 2026-12-27 15:22: 먼저 들어간 문의 방 = 첫 방
				_enter_room()
				return true
	elif tess_phase == Tess.ROOM:
		for p in tess_room.points():
			if p.hits(pos):
				if is_double_tess() and tess_layer == 1:
					_start_mid(p.index)
				else:
					_start_main2(p.index)
				return true
	return false


## 방 진입: 고정 자리·속도(들어간 상태와 무관), frame·입력·연료 탱크 1 이어짐.
func _enter_room() -> void:
	tess_phase = Tess.ROOM
	tess_layer += 1
	ship.riding = null
	ship.global_position = tess_room.global_position + tess_room.entry_pos
	ship.velocity = tess_room.entry_vel
	if ship.velocity.length_squared() > 1.0:
		ship.rotation = ship.velocity.angle()
	flight_trail = PackedVector2Array()
	flight_burn = PackedByteArray()
	_frb_prev = ship.global_position
	_set_layer_view(tess_room.rect(), false)
	tess_phase_changed.emit(tess_phase)


## T157 이중 테서랙트 MAIN2(중간 본 맵): 방 A 포인트 a의 요소를 넣고(주황), 방 A 문을 닫고 방 B 문을 연 뒤 frame 0 준비 단계로
## (tess_phase = MAIN1 — 문 열린 본 맵, 연료 = 탱크 2, 입력 = tess_solution_b, 리플레이 아이템은 아직 맡아 둠).
func _start_mid(k: int) -> void:
	_set_room_point(k)
	tess_phase = Tess.MAIN1
	tess_layer = 2
	_open_tess_element(k)
	tess_room.visible = false
	tess_room = tess_rooms[1] if tess_room == tess_rooms[0] else tess_rooms[0]  # 남은 방(순서 자유, INBOX 2026-12-27 15:22)
	for o in _tess_outlines.get(tess_room.room_id, []):
		o.modulate.a = 1.0
	for h in get_tree().get_nodes_in_group("orange_hole"):
		if h.room_id == tess_room.room_id:
			h.open()
			var ch := get_tree().get_nodes_in_group(COLLAPSE_GROUP)
			if tess_room.hyper and not ch.is_empty():
				h.start_pull((ch[0] as Node2D).global_position, tess_room.pull_seconds)  # T161d 문 B 끌림(층 2 frame 0부터)
	_reset_layer(false)
	_set_layer_view(world_bounds, true)
	tess_phase_changed.emit(tess_phase)


## 본 맵 2(이중은 MAIN3): 고른 포인트의 요소를 넣고(주황), 윤곽·주황 블랙홀을 닫고, frame 0 준비 단계로 다시(연료 = fuel_seconds, 아이템 돌려줌).
func _start_main2(k: int) -> void:
	if is_double_tess():
		_set_room_point(k)
		tess_layer = 4
	else:
		tess_point = k
		tess_layer = 2
	tess_phase = Tess.MAIN2
	_open_tess_element(k)
	tess_room.visible = false
	_reset_layer(true)
	_set_layer_view(world_bounds, true)
	tess_phase_changed.emit(tess_phase)


## 지금 방(tess_room)에서 닿은 포인트를 방 번호 칸에 적는다(방 A = tess_point, 방 B = tess_point_b — 들어간 순서와 무관).
func _set_room_point(k: int) -> void:
	if tess_room.room_id == tess_rooms[0].room_id:
		tess_point = k
	else:
		tess_point_b = k


## 지금 방(tess_room)의 포인트 k 요소를 트리에 넣고(주황), 그 방의 다른 요소·윤곽을 지우고, 그 방 문(주황 블랙홀)을 닫는다.
func _open_tess_element(k: int) -> void:
	var rid: int = tess_room.room_id
	var by_point: Dictionary = _tess_elements.get(rid, {})
	if by_point.has(k):
		for pair in by_point[k]:
			pair[1].add_child(pair[0])
			_orangeify(pair[0])
	# 고르지 않은 요소는 트리 밖이라 따로 지운다(T127e: 나갈 때 Area2D 누수).
	for j in by_point:
		if j != k:
			for pair in by_point[j]:
				pair[0].free()
	_tess_elements.erase(rid)
	for o in _tess_outlines.get(rid, []):
		o.queue_free()
	_tess_outlines.erase(rid)
	for h in get_tree().get_nodes_in_group("orange_hole"):
		if h.room_id == rid:
			h.close()


## 본 맵 층 다시 시작(frame 0 준비 단계). final = 마지막 본 맵(연료 fuel_seconds·리플레이 아이템 돌려줌·solution_thrust),
## 아니면 T157 MAIN2(탱크 2·tess_solution_b).
func _reset_layer(final: bool) -> void:
	frame = 0
	sim_time = 0.0
	launched = false
	launched_at_frame = -1
	thrust_spans = []
	peak_speed = 0.0
	flight_trail = PackedVector2Array()
	flight_burn = PackedByteArray()
	heat = 0.0
	tgf_lock_until = -1
	freeze_until = -1
	for c in get_tree().get_nodes_in_group(CRYO_GROUP):
		c.remove_from_group(CRYO_GROUP)
		c.queue_free()
	star_collected = false
	ship.riding = null
	for p in get_tree().get_nodes_in_group(Gravity.GROUP):  # T158b: FRB 민 파면 기록도 층마다 새로(시뮬 = 층마다 새 run)
		if p.has_method("reset_frb"):
			p.reset_frb()
	_unswallow_layer()  # T162a: 붕괴 블랙홀 = 층 시작 나이로, 앞 층에서 삼킨 것 되돌림(시뮬 = 층마다 새 run)
	for t in get_tree().get_nodes_in_group(TURRET_GROUP):  # T158d: 맞아 사라진 탄 번호도 층마다 새로(149 층 2 빙결이 안 걸렸음)
		if t.has_method("reset_hits"):
			t.reset_hits()
	# T127c: 본 맵 2는 본 맵 1과 독립 — 한 판 한 번 상태(길 탑승·정거장 급유·캡슐 끌기)를 되돌린다(시뮬 = 새 run).
	for n in get_tree().get_nodes_in_group(CONTACT_GROUP):
		if "used" in n:
			n.used = false
	if towing != null:
		towing.towed = false
		towing._ship = null
		towing = null
	tow_frame = -1
	ship.tow_mult = 1.0
	ship.global_position = _ship_start_pos
	ship.rotation = _ship_start_rot
	ship.max_speed = max_speed
	ship.hold()
	ship.show_lock(0, 0)
	ship.show_freeze(0, 0)
	if GameState.replay_mode and final:
		items = _tess_items
		_tess_items = {}
	_rebuild_item_mult()
	_apply_ship_items()
	_heat_on = has_heat_planet()
	if GameState.replay_mode:
		if final:
			input = ThrustInput.replay(solution_thrust, launch_frame)
		else:
			input = ThrustInput.replay(PackedInt32Array(tess_solution_b.get("thrust", [])), int(tess_solution_b.get("launch_frame", 0)))
	for t in get_tree().get_nodes_in_group(TURRET_GROUP):
		if t.is_gun() and not _guns.has(t):
			_guns.append(t)


## 오렌지 요소 외형: 원본 그림 + 주황 modulate + 빛 줄 격자 테(orange_veil). 물리는 원본 그대로.
func _orangeify(el: Node2D) -> void:
	var hy: bool = tess_room != null and tess_room.hyper
	el.modulate = Color.WHITE if hy else Color(1.0, 0.72, 0.42)  # T161d 초강화: 요소 자체 칠(검은 몸 + 주황)을 그대로
	if tess_room != null and tess_room.strong and not hy:
		el.modulate *= BodyClass.TESS_STRONG_TINT  # T145c: 붉은 주황(중력장 링 meta 색은 나눠 둔 값이라 같이 붉어짐)
	_orange_fields(el, hy)
	if el.get("a_path") != null:
		return  # 웜홀 연결 점선(T127e): 색만
	var veil := Sprite2D.new()
	veil.name = "OrangeVeil"
	veil.texture = preload("res://assets/svg/effects/orange_veil.svg")
	var r = el.get("body_radius")
	var rad := float(r) if r != null else 40.0
	if el.get("length") != null:
		rad = float(el.get("length")) * 0.5
	elif el.get("size") is Vector2:
		rad = (el.get("size") as Vector2).length() * 0.5
	veil.scale = Vector2.ONE * (rad + 10.0) / 56.0
	veil.z_index = 1
	el.add_child(veil)


## 오렌지 요소의 중력장 링(dash_color가 있는 자식)을 주황 점선으로(사람 2026-12-17). 요소 modulate(1, 0.72, 0.42)를 곱한 뒤
## TessOutline 주황(1, 0.66, 0.30)이 되도록 나눠 둔다. 알파·반경·굵기는 등급 그대로.
func _orange_fields(n: Node, hy := false) -> void:
	for c in n.get_children():
		if c.get("dash_color") is Color:
			var a: float = (c.get("dash_color") as Color).a
			var tc := BodyClass.COLLAPSE_ACC if hy else Color(1.0, 0.66 / 0.72, 0.30 / 0.42)
			c.set_meta("tess_field", tc)
			c.set("dash_color", Color(tc, a))
			if c is CanvasItem:
				(c as CanvasItem).queue_redraw()
		_orange_fields(c, hy)


## 층 카메라: 작은 맵 = 우주선 카메라 limit, 큰 맵 = StageCamera 범위. 방에서는 Goal 화살표를 숨긴다(보이기만).
func _set_layer_view(r: Rect2, main: bool) -> void:
	var arrow := get_node_or_null("GoalArrowLayer") as CanvasLayer
	if arrow:
		arrow.visible = main
	var sc := get_node_or_null(StageCamera.NAME)
	if sc:
		sc.set_bounds(r, main)
		return
	var cam := ship.get_node_or_null("Camera2D") as Camera2D
	if cam:
		cam.limit_left = int(r.position.x)
		cam.limit_top = int(r.position.y)
		cam.limit_right = int(r.end.x)
		cam.limit_bottom = int(r.end.y)
		cam.reset_smoothing()


## 큰 맵(T48): world_bounds가 화면(뷰포트)보다 한 축이라도 크다. 크기는 스테이지마다(하드코딩 없음).
func is_big_map() -> bool:
	var vp := get_viewport_rect().size
	return world_bounds.size.x > vp.x + 0.5 or world_bounds.size.y > vp.y + 0.5


func _setup_camera_limits() -> void:
	var cam := ship.get_node_or_null("Camera2D") as Camera2D
	if is_big_map():
		# 큰 맵은 StageCamera(둘러보기·따라가기)가 맡는다. 우주선 카메라는 끈다.
		if cam:
			cam.enabled = false
		var sc := StageCamera.new()
		sc.setup(self)
		add_child(sc)
		_add_goal_arrow()
		return
	_add_goal_arrow()
	if not cam:
		return
	cam.limit_left = int(world_bounds.position.x)
	cam.limit_top = int(world_bounds.position.y)
	cam.limit_right = int(world_bounds.position.x + world_bounds.size.x)
	cam.limit_bottom = int(world_bounds.position.y + world_bounds.size.y)


## Goal 화살표(T48 큰 맵 화면 밖 + T96f HUD에 가려진 Goal, 모든 스테이지). 보이기 전용.
func _add_goal_arrow() -> void:
	var layer := CanvasLayer.new()
	layer.name = "GoalArrowLayer"
	layer.layer = 9  # HUD(10) 아래
	var arrow := GoalArrow.new()
	arrow.name = "GoalArrow"
	arrow.goal = goal
	layer.add_child(arrow)
	add_child(layer)


func _physics_process(_delta: float) -> void:
	_stay_frames += 1
	if finished:
		if finale_active and not finale.ride:
			_finale_step()
			_update_lens(false)
		return
	if not launched and input.should_launch(frame):
		launch()
	var thrust := launched and input.is_thrusting(frame)
	for m in get_tree().get_nodes_in_group("sim_mover"):
		m.sim_tick(sim_time)
	_apply_collapse()
	if launched:
		# T64 은하수 길: 탄 동안은 중력·접촉 오브젝트·능력 영역을 모두 건너뛰고 길을 따라간다(위험물·코로나·맵 밖은 그대로).
		var was_riding := ship.riding != null
		var frame_pos := ship.global_position
		_frame_pos = frame_pos
		# T80 TGF: 프레임 시작 위치로 섬광 판정 → 잠긴 동안 추진 무시(연료도 안 씀). 길 위 프레임은 판정하지 않는다.
		if not was_riding:
			_apply_tgf(frame_pos)
		# T110a 봉인탄: 같은 자리(프레임 시작 위치), 길 위에서도 맞는다. 잠김은 TGF와 같은 변수·그림.
		_apply_shells(frame_pos)
		_apply_rescue(frame_pos)
		if frame < tgf_lock_until:
			tgf_locked_frames += 1
			thrust = false
		ship.show_lock(tgf_lock_until - frame, frame)
		# T110b 빙결: 멈춘 프레임은 중력·추진·연료·접촉·능력·피날레 진입을 모두 건너뛴다(위험물·맵 밖·Goal은 그대로). 시뮬 sim29.
		var frozen := frame < freeze_until
		if frozen:
			frozen_frames += 1
			thrust = false
		ship.show_freeze(freeze_until - frame, frame)
		_record_thrust(thrust and ship.fuel_remaining > 0.0)
		if frozen:
			ship.stop_booster()
		elif was_riding:
			ship.ride_step(DT, thrust, frame)
		else:
			var a := Vector2.ZERO
			var gun_on := false
			for g in get_tree().get_nodes_in_group(Gravity.GROUP):
				var gm := _gun_mult(g)
				gun_on = gun_on or gm != 1.0
				a += g.get_gravity_accel(ship.global_position) * (float(_item_mult.get(g, 1.0)) * gm)
			if gun_on:
				gun_frames += 1
			a += _wind_accel(ship.global_position)
			a += _frb_accel(_frb_prev, ship.global_position)
			ship.add_external_accel(a)
			ship.sim_step(DT, thrust, frame)
		if not frozen and ship.fuel_remaining <= 0.0 and ship.fuel_max > 0.0 and pet_roll("fuel"):
			ship.fuel_remaining = ship.fuel_max * PET_FUEL
			pet_fueled = true
			Audio.sfx("refuel")
		_update_shield()
		if frozen:
			_apply_hazards()
			_frb_prev = frame_pos
			if not _layer_rect().grow(bounds_margin).has_point(ship.global_position):
				game_over("MAP_OUT")
			if towing:
				towing.follow()
			flight_trail.append(ship.global_position)
			flight_burn.append(0)
			_update_lens(launched)
			frame += 1
			sim_time = frame * DT
			return
		if _check_sign():
			frame += 1
			sim_time = frame * DT
			return
		# 피날레 진입. 진짜 물리(ride, T96g): 속도 상한만 풀고 이 프레임부터 평소 그대로(접촉·능력·위험·맵 밖·입력·Goal).
		# 경로 모드(T85 테스트 씬만): 진입 프레임에 WIN 확정, 이 프레임의 접촉·능력·위험·맵 밖 판정은 하지 않는다.
		if finale != null and not finale_active and finale.contains(ship.global_position):
			if finale.ride:
				_enter_ride_finale()
			else:
				_start_finale()
				frame += 1
				sim_time = frame * DT
				return
		if not was_riding:
			# 우주선을 직접 바꾸는 오브젝트(반사판·충전 정거장, T23·은하수 길 입구 T64)는 Area 시그널 지연 없이 여기서 판정한다.
			for c in get_tree().get_nodes_in_group(CONTACT_GROUP):
				c.ship_contact(ship, frame)
		else:
			for c in get_tree().get_nodes_in_group(RIDE_CONTACT_GROUP):
				c.ship_contact(ship, frame)
		# T126a 테서랙트: 주황 블랙홀 코어 → 방, 방 포인트 → 본 맵 2(frame 0 준비 단계로 다시, frame++ 없음).
		if tess_room != null and tess_phase != Tess.MAIN2 and _tess_step():
			if not launched:  # 본 맵 층으로 넘어감(frame 0 준비 단계): frame++ 없음. 방 진입이면 이어서 센다.
				return
			flight_trail.append(ship.global_position)
			flight_burn.append(0)
			frame += 1
			sim_time = frame * DT
			return
		if ship.riding == null:
			_apply_abilities()
		_apply_hazards()
		_frb_prev = frame_pos
		peak_speed = maxf(peak_speed, ship.velocity.length())
		if not _layer_rect().grow(bounds_margin).has_point(ship.global_position):
			game_over("MAP_OUT")
		if towing:
			towing.follow()
		flight_trail.append(ship.global_position)
		flight_burn.append(1 if thrust_spans.size() > 0 and thrust_spans[-1].y == frame + 1 else 0)
	_update_lens(launched)
	frame += 1
	sim_time = frame * DT


## 중력 렌즈(T97): 우주선 그림만 렌즈 어긋남 합만큼 옮긴다(준비·비행·피날레, 결과 뒤엔 마지막 그림 그대로). 물리·판정과 무관.
## count = 출발 뒤 평소 프레임이면 어긋난 프레임을 센다.
func _update_lens(count: bool) -> void:
	if _lenses.is_empty():
		return
	var pos := ship.global_position
	var off := Vector2.ZERO
	var off2 := Vector2.ZERO  # T151b 둘째 상: 보통 렌즈는 같은 어긋남, 링은 반대
	var turn := 0.0  # 아인슈타인 링: 두 상의 머리 회전(2026-12-24)
	var two := false
	var w := 0.0
	for l in _lenses:
		var lw: float = l.weight(pos)
		w = maxf(w, lw)
		if l.has_method("images"):
			var im: Array = l.images(pos)
			off += im[0]
			off2 += im[1]
			turn += im[2]
			two = two or (lw > 0.0 and l.doubles())
		else:
			off += l.shift * lw
			off2 += l.shift * lw
	ship.set_lens_offset(off, turn)
	ship.set_ghost(two, off2, turn)
	if count:
		if w > 0.0:
			lens_frames += 1
		if w >= 1.0:
			lens_full_frames += 1
		if two:
			ring_frames += 1


func _unhandled_input(event: InputEvent) -> void:
	if GameState.replay_mode:
		return
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	if Keys.hit(k, "launch"):
		launch()
	elif Keys.hit(k, "restart"):
		GameState.restart_stage()
	elif k.keycode == KEY_ESCAPE:
		get_viewport().set_input_as_handled()
		open_menu()


## Esc·"Esc 메뉴": 판을 멈추고 메뉴(PauseMenu). 끝난 판은 멈출 것이 없으니 바로 스테이지 선택.
func open_menu() -> void:
	if finished:
		GameState.goto_stage_select()
	else:
		PauseMenu.open(self)


## 능력 행성(T30): 서리 영역이면 속도를 깎고(프레임당 한 번), 열 영역이면 열이 쌓이고 밖이면 식는다.
## 열 1 → 폭발 + HEAT(frame++ 전 판정, 맵 밖보다 먼저). 수치는 BodyClass 능력 표. 시뮬 sim12와 같은 식.
## T42: 자기장 영역들의 spin 합 × MAG_TURN × DT만큼 속도를 돌린다(속력 그대로, 회전 = 속도 방향).
##   가스 구름 안이면 우주선을 숨긴다(물리 없음). 순서: 서리 → 자기장(+ T65 지자기 폭풍) → 열 → 구름.
func _apply_abilities() -> void:
	var fr := frame
	var planets := get_tree().get_nodes_in_group(ABILITY_GROUP)
	var clouds := get_tree().get_nodes_in_group(CLOUD_GROUP)
	var geos := get_tree().get_nodes_in_group(GEO_GROUP)
	var hurrs := get_tree().get_nodes_in_group(HURR_GROUP)
	var cryos := get_tree().get_nodes_in_group(CRYO_GROUP)
	if planets.is_empty() and clouds.is_empty() and geos.is_empty() and hurrs.is_empty() and cryos.is_empty():
		return
	var pos := ship.global_position
	var frost := false
	var hot := false
	var mag := false
	var spark := false
	var turn := 0.0  # T141b: float(캐링턴 × 1.5 · 허리케인 × 2). 정수 spin만 더하면 옛 int 합과 같은 값
	var mturn := 0  # T91 마그네타 spin 합
	var drag := 0.0  # T136a: 서리 감속(센 값 하나 — 액체질소 × LN2_DRAG)
	var hot_rate := 0.0  # T136a: 열 오름(센 값 하나 — 용암 × LAVA_HEAT)
	var spark_rate := 0.0  # T145b: 요정 열 오름(센 값 하나 — 거대 요정 × GIANT_SPRITE_HEAT)
	var spark_fuel := 0.0  # T161g: 요정 급유(센 값 하나 — 검은 요정 × BLACK_SPRITE_FUEL, 원본 = SPRITE_FUEL)
	for p in planets:
		if p.in_zone(pos):
			if p.is_ice():
				frost = true
				drag = maxf(drag, p.ice_drag())
			elif p.is_fire():
				hot = true
				hot_rate = maxf(hot_rate, p.heat_rate())
			elif p.is_sprite():
				spark = true
				spark_rate = maxf(spark_rate, p.sprite_heat())
				spark_fuel = maxf(spark_fuel, p.sprite_fuel())
			elif p.is_wind():
				pass  # T74: 바람은 _wind_accel()이 중력과 같은 자리에서 더한다
			elif p.is_magnetar():
				mag = true
				mturn += int(p.spin)
				mgr_frames += 1
			else:
				mag = true  # 시계·반시계가 겹쳐 turn 0이어도 전기 불꽃은 보인다
				if p.f_strong():
					turn += p.spin * p.mag_turn_mult()  # T145b 자기꼬리 × MAGTAIL_TURN
				else:
					turn += int(p.spin)
	for c in cryos:  # T151a 극저온 서리(피날레 중엔 꺼짐 — 포대가 안 쏘는 것과 같음)
		if not finale_active and c.in_zone(pos, fr):
			frost = true
			drag = maxf(drag, BodyClass.ICE_DRAG)
	for g in geos:  # T65: 이 프레임의 방향(시뮬 sim16 geo와 같은 frame), T141b 캐링턴 × CARRINGTON_TURN
		if g.in_zone(pos):
			mag = true
			turn += g.spin_at(fr) * g.turn_mult()
	for h in hurrs:  # T141b 허리케인 바깥 고리(시뮬 sim37 HUf, 폭풍 자리 = 이 프레임 sim_tick)
		if h.in_ring(pos):
			mag = true
			turn += h.ring_turn()
	# T96j 서리·열 상쇄: 서리 영역과 화염 열 영역 안에 동시에 있으면 둘 다 효과 없음(감속 없음, 열 그대로). 시뮬 sim25 steam_f.
	var steam := frost and hot
	if steam:
		steam_frames += 1
		frost = false
	if frost:
		ship.velocity *= 1.0 - drag * DT
	_rotate_ship(turn, mturn)
	# T58 붉은 요정: 연료가 차고(상한 = 탱크) 열이 화염의 SPRITE_HEAT배로 오른다(화염 영역도 안이면 화염 값).
	if spark:
		sprite_frames += 1
		ship.fuel_remaining = minf(ship.fuel_max, ship.fuel_remaining + spark_fuel * DT)
	if _heat_on:
		var rate := -BodyClass.HEAT_COOL
		if steam:
			rate = 0.0
		elif hot:
			rate = hot_rate
		elif spark:
			rate = spark_rate
		heat = clampf(heat + rate * DT, 0.0, 1.0)
	var hidden := false
	for c in clouds:
		if c.hides(pos):
			hidden = true
	if hidden:
		cloud_frames += 1
	ship.set_cloaked(hidden)
	ship.show_ability(frost, heat, mag, fr)
	if heat >= 1.0 and not finished and not _pet_cools():
		ship.explode()
		game_over("HEAT")


## 자기장 회전(T42·T91): 자기장 행성·지자기 spin 합 turn, 마그네타 spin 합 mturn. 마그네타가 없으면 T42와 같은 값(시뮬 sim20).
func _rotate_ship(turn: float, mturn: int) -> void:
	if turn == 0.0 and mturn == 0:
		return
	ship.velocity = ship.velocity.rotated((turn * BodyClass.MAG_TURN + mturn * BodyClass.MGR_TURN) * DT)
	if ship.velocity.length_squared() > 1.0:
		ship.rotation = ship.velocity.angle()


## 바람(T74): 직선 띠와 바람 능력 행성의 가속 합(연료 안 씀). 중력처럼 sim_step 전에 더해 속도 상한이 그대로 걸린다.
## 중력 아이템 배율은 곱하지 않는다(바람은 능력, 능력 무효면 in_zone이 false). 시뮬 sim17과 같은 식.
func _wind_accel(pos: Vector2) -> Vector2:
	var w := Vector2.ZERO
	var hit := false
	for b in get_tree().get_nodes_in_group(WIND_GROUP):
		if b.in_zone(pos):
			w += b.wind_accel(pos)
			hit = true
	for p in get_tree().get_nodes_in_group(ABILITY_GROUP):
		if p.is_wind() and p.in_zone(pos):
			w += p.wind_accel(pos)
			hit = true
	if hit:
		wind_frames += 1
	var jet := false
	for p in get_tree().get_nodes_in_group(ABILITY_GROUP):  # T80 블루 제트: 같은 자리(적분 전)
		if p.is_blue():
			var a: Vector2 = p.blue_accel(pos)
			if a != Vector2.ZERO:
				w += a
				jet = true
	if jet:
		jet_frames += 1
	return w


## TGF(T80): 섬광 프레임에 영역 안이면 잠김 끝을 frame + TGF_LOCK_F로(섬광이 이어지면 늘어남). 시뮬 sim19와 같은 식.
## T145a: 잠김 = 행성 tgf_lock_f()(강화 TGF 120), max로 합침(원본만이면 옛 식과 같음, 시뮬 sim38).
func _apply_tgf(pos: Vector2) -> void:
	for p in get_tree().get_nodes_in_group(ABILITY_GROUP):
		if p.is_tgf() and p.tgf_hits(pos, frame):
			tgf_lock_until = maxi(tgf_lock_until, frame + p.tgf_lock_f())


## 추진 봉인탄(T110a): 프레임 시작 위치가 탄에 닿으면 그 탄이 사라지고 SEAL_LOCK_F 잠김(보호막 READY면 대신 깨짐). 피날레 중엔 쏘지 않는다.
## T110b: 빙결탄 = 같은 자리에서 FREEZE_F 멈춤(보호막 같음), 급유 캡슐 = 연료 + 지급량 × CAPSULE_RATIO(보호막 무관). 포대 트리 순서. 시뮬 sim29와 같은 식.
## T151b: 확산 봉인탄(strong SHELL) = 사거리 끝 터짐도 맞음(burst_hits), 잠김 BURST_LOCK_F. 시뮬 sim42.
func _apply_shells(pos: Vector2) -> void:
	if finale_active:
		return
	for t in get_tree().get_nodes_in_group(TURRET_GROUP):
		if not t.fires_shot() or not (t.shell_hits(pos, frame) or t.burst_hits(pos, frame)):
			continue
		if t.is_tanker():
			ship.fuel_remaining = minf(ship.fuel_max, ship.fuel_remaining + ship.fuel_max * BodyClass.CAPSULE_RATIO)
			capsule_hits += 1
		else:
			if shield_state == Shield.READY:
				shield_state = Shield.BROKEN
				shield_break_frame = frame
				_shield_last_in = frame
				ship.show_shield(shield_state, frame, shield_break_frame)
			elif t.is_freeze():
				freeze_until = frame + t.freeze_f()
				freeze_hits += 1
				if t.leaves_frost():
					_add_cryo_frost(pos)
			else:
				tgf_lock_until = maxi(tgf_lock_until, frame + t.seal_f())  # T151b: 긴 쪽이 남음(원본 봉인탄이 90·120f 잠김을 줄이지 않게)
				seal_hits += 1


## 극저온탄(T151a)이 맞은 자리의 서리 영역. 맞은 프레임부터 CRYO_FROST_F. 시뮬 sim41 cfu.
func _add_cryo_frost(pos: Vector2) -> void:
	var c := Node2D.new()
	c.set_script(CRYO_FROST)
	add_child(c)
	c.start(pos, frame)


## 구조 캡슐(T118a): 프레임 시작 위치(탄 판정 다음, 길 위·멈춘 프레임에도)가 표류 중인 캡슐에 닿으면 끌기 시작 → 추진 × RESCUE_THRUST.
## 한 번에 하나만 끈다. 시뮬 sim30과 같은 식.
func _apply_rescue(pos: Vector2) -> void:
	if towing != null:
		return
	for c in get_tree().get_nodes_in_group(RESCUE_GROUP):
		if c.pick_hits(pos, frame):
			towing = c
			tow_frame = frame
			c.start_tow(ship)
			ship.tow_mult = BodyClass.RESCUE_THRUST
			return


## 중력건(T118a) 배율: 이 중력원을 노리는 건들의 곱(피날레 중엔 1). 아이템 배율과 곱한다.
func _gun_mult(g: Node) -> float:
	if _guns.is_empty() or finale_active:
		return 1.0
	var m := 1.0
	for t in _guns:
		m *= t.gun_mult(g, frame)
	return m


## 이 중력원의 최종 배율(아이템 × 건들, T151a 역중력건 링 화살표가 부호를 따름). 그림용.
func net_gravity_mult(g: Node) -> float:
	return float(_item_mult.get(g, 1.0)) * _gun_mult(g)


## 전파 돌풍(T76a): 이번 프레임에 파면이 지난 FRB 행성마다 바깥쪽 FRB_PUSH를 가속(÷DT)으로 바꿔 더한다 → 적분에서
## 속도 += push, 속도 상한 그대로. 연료 안 씀, 중력 아이템 배율 밖(능력 무효면 frb_push가 0). 시뮬 sim18과 같은 식.
func _frb_accel(prev: Vector2, pos: Vector2) -> Vector2:
	var w := Vector2.ZERO
	for p in get_tree().get_nodes_in_group(ABILITY_GROUP):
		if p.is_frb():
			var v: Vector2 = p.frb_push(prev, pos, frame)
			if v != Vector2.ZERO:
				w += v / DT
				frb_pushes += 1
	return w


## 태양 코로나(T58): 선체 캡슐이 코로나 안이면 CORONA(T80: 켜진 자이언트 제트 빔 안이면 JET, T91: SGR 링에 닿으면 SGR)(frame++ 전 판정, 맵 밖보다 먼저). 보호막이 막는다.
func _apply_hazards() -> void:
	if finished:
		return
	for s in get_tree().get_nodes_in_group(SUN_GROUP):
		if s.corona_hits(ship):
			game_over("CORONA")
			return
	for p in get_tree().get_nodes_in_group(ABILITY_GROUP):  # T80 자이언트 제트: 켜진 빔 안(우주선 중심)
		if p.is_giant() and p.giant_hits(ship.global_position, frame):
			game_over("JET")
			return
		if p.is_magnetar() and p.sgr_hits(_frame_pos, ship.global_position, frame):  # T91 SGR 링
			game_over("SGR")
			return
		if p.is_magnetar() and p.flare_hits(_frame_pos, ship.global_position, frame):  # T145b 거대 링
			game_over("FLARE")
			return
	for t in get_tree().get_nodes_in_group(TURRET_GROUP):  # T110a 포대 몸체(HAZARD) + 레이저 빔(LASER, 피날레 중엔 안 쏨)
		if t.body_hits(ship):
			game_over("HAZARD")
			return
		if not finale_active and t.is_laser() and t.laser_hits(ship.global_position, frame):
			game_over("LASER")
			return
	for c in get_tree().get_nodes_in_group(COMET_GROUP):  # T141a 혜성 꼬리(우주선 중심)
		if c.tail_hits(ship.global_position):
			game_over("COMET")
			return
	for h in get_tree().get_nodes_in_group(SMBH_GROUP):  # T141a 강착원반 고리(우주선 중심, 건넘 포함)
		if h.disk_hits(_frame_pos, ship.global_position, frame):
			game_over("DISK")
			return
	for h in get_tree().get_nodes_in_group(COLLAPSE_GROUP):  # T161a 지평선(우주선 중심) → 시간 초과(피날레 전)
		if h.swallows_point(ship.global_position):
			game_over("BLACK_HOLE")
			return
		if not finale_active and h.timed_out(frame):  # T162a: 층 시작 나이 + frame
			game_over("COLLAPSE")
			return


## 열을 올리는 능력 행성(화염·붉은 요정)이 있는가(열 게이지를 보일지). HUD가 스테이지 _ready 전에 부르므로 그룹이 아니라 자식을 훑는다.
func has_heat_planet() -> bool:
	for n in find_children("*", "Area2D", true, false):
		if n.has_method("is_hot") and n.is_hot():
			return true
	return false


## 준비 단계를 끝내고 출발한다. 두 번째 호출과 결과가 난 뒤의 호출은 무시한다.
func launch() -> void:
	if launched or finished:
		return
	launched = true
	launched_at_frame = frame
	_frb_prev = ship.global_position
	if tess_room == null or (tess_phase == Tess.MAIN1 and tess_layer == 0):  # T126a: 본 맵 2 출발은 같은 시도(T157: MAIN2·MAIN3도)
		GameState.record_launch(stage_id)
	if tess_room != null and tess_phase == Tess.MAIN1:
		_tess_locked = items.duplicate()
	ship.release()
	peak_speed = ship.velocity.length()
	_shield_areas = []
	for area in find_children("*", "Area2D", true, false):
		if _shield_blocks_area(area):
			_shield_areas.append(area)
	stage_launched.emit()
	# 출발 순간 이미 겹쳐 있던 Area(장애물·행성·Goal·웜홀)는 body_entered를 다시 보내지 않으므로 직접 알린다.
	for area in find_children("*", "Area2D", true, false):
		if finished:
			break
		var ar := area as Area2D
		if not ar.monitoring or ar == ship.reach:
			continue
		if ar.overlaps_body(ship):
			ar.body_entered.emit(ship)
		elif ar.overlaps_area(ship.reach):
			ar.area_entered.emit(ship.reach)


## 준비 단계에서 중력원(path = 루트 기준 노드 경로)에 아이템을 건다. 출발 뒤·개수 부족·중력원 아님이면 false.
func arm_item(path: String, item: String) -> bool:
	if tess_phase == Tess.ROOM or is_item_locked(path):  # 방에는 준비 단계가 없다(INBOX 2026-12-17: 본 맵 1·2 준비 단계)
		return false
	if launched or finished or not _is_item_target(path) or not GameState.item_fits(item, get_node(path)):
		return false
	if not GameState.arm_item(stage_id, path, item):
		return false
	items[path] = item
	_rebuild_item_mult()
	return true


## 준비 단계에서 우주선 아이템(T56: 연료 1.5배·보호막)을 걸거나 푼다. 종류마다 하나, 천체 아이템과 함께 쓸 수 있다.
func arm_ship_item(item: String) -> bool:
	if tess_phase == Tess.ROOM:
		return false
	if launched or finished or not GameState.is_ship_item(item):
		return false
	var key := GameState.ship_key(item)
	if is_item_locked(key):
		return false
	if not GameState.arm_item(stage_id, key, item):
		return false
	items[key] = item
	_apply_ship_items()
	return true


func disarm_ship_item(item: String) -> void:
	disarm_item(GameState.ship_key(item))


func has_ship_item(item: String) -> bool:
	return items.has(GameState.ship_key(item))


## 본 맵 1에서 출발할 때 걸려 있던 아이템인가(본 맵 2에서 풀기·바꾸기 불가, INBOX 2026-12-17).
func is_item_locked(path: String) -> bool:
	return tess_layer > 0 and tess_phase != Tess.ROOM and _tess_locked.has(path)  # T157: 이중 MAIN2·MAIN3도


func disarm_item(path: String) -> void:
	if launched or finished or is_item_locked(path):
		return
	GameState.disarm_item(stage_id, path)
	items.erase(path)
	_rebuild_item_mult()
	_apply_ship_items()


## 아이템을 걸 수 있는 노드인가: 중력원 또는 item_target(가스 구름, T42). 종류별 규칙은 GameState.item_fits.
func _is_item_target(path: String) -> bool:
	var n := get_node_or_null(path)
	if n != null:
		for r in tess_rooms:
			if r.is_ancestor_of(n):
				return false  # 테서랙트 방 안 천체: 방에는 준비 단계가 없다(INBOX 2026-12-17)
	return n != null and (n.is_in_group(Gravity.GROUP) or n.is_in_group(ITEM_TARGET_GROUP))


## 배율 표를 다시 만들고, 능력 행성의 ability_on을 건 아이템에 맞춘다(T36 능력 무효: 아이템이 껐던 것을 다시 켜고
## → ability_off 걸린 것만 끈다. 아이템이 끄지 않은 것(ReplayRunner `ability_off` 테스트)은 건드리지 않는다).
func _rebuild_item_mult() -> void:
	_item_mult = {}
	for n in _ability_off_nodes:
		if is_instance_valid(n):
			n.set("ability_on", true)
	_ability_off_nodes = []
	for p in items:
		if str(p).begins_with(GameState.SHIP_KEY_PREFIX):
			continue
		if _is_item_target(p) and GameState.item_fits(items[p], get_node(p)):
			var n := get_node(p)
			_item_mult[n] = GameState.item_mult(items[p])
			if items[p] == "ability_off":
				n.set("ability_on", false)
				_ability_off_nodes.append(n)


## 우주선 아이템을 반영한다(준비 단계에서만 바뀐다): 연료 탱크와 보호막 상태.
func _apply_ship_items() -> void:
	var base := tess_fuel_seconds if tess_room != null and tess_phase == Tess.MAIN1 else fuel_seconds
	if tess_room != null and tess_phase == Tess.MAIN1 and tess_layer == 2 and tess_fuel_seconds_b >= 0.0:
		base = tess_fuel_seconds_b  # T157 이중 MAIN2 = 탱크 2
	ship.set_fuel(base * (FUEL_BOOST if has_ship_item("fuel_boost") else 1.0))
	shield_state = Shield.READY if has_ship_item("shield") else Shield.NONE
	_pet_shield = false
	pet_fueled = false
	ship.shield_color = Color("#A9B3FF")
	ship.show_shield(shield_state, frame, shield_break_frame)


## 외계 친구를 데려온다("" = 없음). _ready가 고른 친구로 부른다.
func set_pet(id: String) -> void:
	pet_id = id
	if pet != null:
		pet.queue_free()
		pet = null
	if id == "":
		return
	pet = Node2D.new()
	pet.set_script(preload("res://scenes/objects/ship/Pet.gd"))
	add_child(pet)
	pet.setup(id, ship)


## 외계 친구가 돕는가. kind = Skins.PET_CHANCE 키. 부를 때 한 번 굴리고, 성공하면 이 판에서는 다시 돕지 않는다.
func pet_roll(kind: String) -> bool:
	if pet_id == "" or _pet_done or _pet_rolled.has(kind):
		return false
	_pet_rolled[kind] = true
	var rng := RandomNumberGenerator.new()
	rng.seed = hash("%s/%d/%s" % [stage_id, int(GameState.get_stat(stage_id, "attempts")), kind])
	_pet_done = rng.randf() < GameState.Skins.pet_chance(pet_id, kind)
	if _pet_done and pet != null:
		pet.cheer()
	return _pet_done


## 과열(화염 행성·붉은 요정 공통 열 게이지): 외계 친구의 보호막이 SHIELD_GRACE(0.5초) 동안 버텨 준다. 그 안에 열 영역을 못 벗어나면 터진다.
## 아이템 보호막은 열을 막지 않으므로 남아 있어도 그대로 둔다.
func _pet_cools() -> bool:
	if frame < _heat_guard_until:
		return true
	if not pet_roll("shield"):
		return false
	_heat_guard_until = frame + SHIELD_GRACE
	if shield_state != Shield.READY:
		_pet_shield_up()
	return true


func _pet_shield_up() -> void:
	shield_state = Shield.BROKEN
	shield_break_frame = frame
	_shield_last_in = frame
	_pet_shield = true
	ship.shield_color = GameState.Skins.find("pet", pet_id).color
	ship.show_shield(shield_state, frame, shield_break_frame)


## 보호막이 막는 위험물인가: 행성 몸체(PlanetGravity: 중력원 Area2D, death_reason 없음) 또는 막는 사유의 ObstacleHazard.
func _shield_blocks_area(area: Area2D) -> bool:
	var r = area.get("death_reason")
	if r == null:
		return area.is_in_group(Gravity.GROUP)
	return SHIELD_BLOCKS.has(str(r))


## 깨진 보호막: 막는 위험물과 겹쳐 있으면 무적을 늘리고, 마지막 겹침 뒤 SHIELD_GRACE가 지나면 다 쓴다.
func _update_shield() -> void:
	if shield_state == Shield.BROKEN:
		for a in _shield_areas:
			if is_instance_valid(a) and a.overlaps_body(ship):
				_shield_last_in = frame
				break
		for s in get_tree().get_nodes_in_group(SUN_GROUP):
			if s.corona_hits(ship):
				_shield_last_in = frame
		for p in get_tree().get_nodes_in_group(ABILITY_GROUP):
			if p.is_giant() and p.giant_hits(ship.global_position, frame):
				_shield_last_in = frame
			if p.is_magnetar() and (p.sgr_hits(_frame_pos, ship.global_position, frame) or p.flare_hits(_frame_pos, ship.global_position, frame)):
				_shield_last_in = frame
		for t in get_tree().get_nodes_in_group(TURRET_GROUP):
			if t.body_hits(ship) or (not finale_active and t.is_laser() and t.laser_hits(ship.global_position, frame)):
				_shield_last_in = frame
		for c in get_tree().get_nodes_in_group(COMET_GROUP):  # T141a
			if c.tail_hits(ship.global_position):
				_shield_last_in = frame
		for h in get_tree().get_nodes_in_group(SMBH_GROUP):
			if h.disk_hits(_frame_pos, ship.global_position, frame):
				_shield_last_in = frame
		if frame - _shield_last_in > SHIELD_GRACE:
			shield_state = Shield.SPENT
	if shield_state != Shield.NONE:
		ship.show_shield(shield_state, frame, shield_break_frame)


## 보호막이 이 실패를 막는가. 막으면 첫 충돌에서 깨진다(통과 방식).
func _shield_absorbs(reason: String) -> bool:
	if not SHIELD_BLOCKS.has(reason):
		return false
	if shield_state == Shield.READY:
		shield_state = Shield.BROKEN
		shield_break_frame = frame
		_shield_last_in = frame
		ship.show_shield(shield_state, frame, shield_break_frame)
		return true
	if shield_state == Shield.BROKEN and frame - _shield_last_in <= SHIELD_GRACE and (not _pet_shield or PET_BLOCKS.has(reason)):
		return true
	# 아이템 보호막이 없거나 다 쓴 뒤: 외계 친구.
	if not PET_BLOCKS.has(reason) or not pet_roll("shield"):
		return false
	_pet_shield_up()
	return true


## 연료가 탄 프레임이면 구간을 열거나 늘인다.
func _record_thrust(burning: bool) -> void:
	if not burning:
		return
	if thrust_spans.size() > 0 and thrust_spans[-1].y == frame:
		thrust_spans[-1] = Vector2i(thrust_spans[-1].x, frame + 1)
	else:
		thrust_spans.append(Vector2i(frame, frame + 1))


func fuel_ratio() -> float:
	return ship.fuel_ratio()


## StarPickup이 부른다. 출발 전·결과가 난 뒤에는 무시하고 false를 돌려준다.
func collect_star() -> bool:
	if not launched or finished or star_collected or tess_phase != Tess.MAIN2:
		return false
	star_collected = true
	return true


func game_over(reason: String) -> void:
	if finished or not launched:
		return
	if _shield_absorbs(reason):
		return
	_mark_finale_end(false)
	_finish()
	if _whiteout:
		_whiteout.target = 0.0  # T161a: 실패하면 번짐을 되돌림
	for h in get_tree().get_nodes_in_group(COLLAPSE_GROUP):  # INBOX 12-28 02:40: 실패하면 몸체도 원래 크기
		if h.has_method("set_surge"):
			h.set_surge(0.0)
	_surge_start = -1
	stage_failed.emit(reason)


## 별자리 찾기: 우주선 중심이 자리 안이면 저장하고 판을 멈춘다(사람 2026-12-28). 접촉·위험·Goal 판정보다 먼저라 찾기가 이긴다.
func _check_sign() -> bool:
	if zodiac == null or GameState.replay_mode or GameState.has_sign(stage_id):
		return false
	if ship.global_position.distance_to(zodiac.global_position) >= GameState.Zodiac.REACH:
		return false
	GameState.record_sign(stage_id)
	_mark_finale_end(false)
	_finish()
	flight_trail.append(ship.global_position)
	flight_burn.append(0)
	zodiac.reveal()
	sign_found.emit(zodiac.index)
	return true


func win() -> void:
	if finished or not launched or tess_phase == Tess.ROOM:  # INBOX 2026-12-17 14:40: Goal은 본 맵 1·2(방 제외)
		return
	_mark_finale_end(true)
	_finish()
	if _whiteout:
		_whiteout.target = 1.0  # T161a: Goal에서 다 하얘짐(TC가 크레딧으로)
	_record_rescue()
	var ratio := fuel_ratio()
	GameState.add_play_seconds(stage_id, _take_stay_seconds(), false)
	GameState.record_clear(stage_id, star_collected, ratio)
	stage_cleared.emit(star_collected, ratio)


## 플레이 기록(T38): 떠날 때(R·Esc·다음·선택)와 창을 닫을 때 머문 시간을 넘긴다.
## 구조(T118a) = 캡슐을 끄는 채 WIN(경로 모드 피날레 진입 포함). 저장은 GameState(리플레이·테스트 씬 제외).
func _record_rescue() -> void:
	GameState.last_rescue = {}
	if towing != null:
		rescued = true
		GameState.record_rescue(stage_id)


func _exit_tree() -> void:
	GameState.add_play_seconds(stage_id, _take_stay_seconds())


func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		GameState.add_play_seconds(stage_id, _take_stay_seconds())


func _take_stay_seconds() -> float:
	var s := _stay_frames * DT
	_stay_frames = 0
	return s


## 경로 모드 피날레 진입(T85, ride = false — 테스트 씬만): win()과 같은 기록을 지금 하고, 결과 시그널은 연출 뒤(_finale_step)로 미룬다.
## finished = true라 이후 game_over·win·별·입력·맵 밖은 모두 무시된다.
func _start_finale() -> void:
	finished = true
	finale_active = true
	ship.riding = null
	_finale_result = [star_collected, fuel_ratio()]
	_record_rescue()
	GameState.add_play_seconds(stage_id, _take_stay_seconds(), false)
	GameState.record_clear(stage_id, star_collected, _finale_result[1])
	_finale_speed = maxf(ship.velocity.length(), BodyClass.FINALE_MIN_SPEED)
	finale.begin(ship.global_position, ship.velocity, goal.global_position)
	finale_started.emit()


## 진짜 물리 피날레 진입(ride, T96g 사람 결정 2026-12-10): 피날레 = 손 안 대도 굴러가게 설계한 평소 구간.
## 입력·실패·별·Goal 모두 평소대로이고, 바뀌는 것은 속도 상한(ride_max_speed)뿐. 결과는 win()/game_over()가 낸다.
func _enter_ride_finale() -> void:
	finale_active = true
	_finale_enter_frame = frame
	finale.begin_ride()
	ship.max_speed = finale.ride_max_speed
	finale_started.emit()


## 진짜 물리 피날레 중 결과(테스트 OBJ arrived·finage): Goal에 닿았나, 진입부터 결과까지 프레임 수.
func _mark_finale_end(arrived: bool) -> void:
	if finale_active and finale.ride:
		finale_arrived = arrived
		_done_age_mark = frame - _finale_enter_frame


## 경로 모드 피날레 한 프레임(보이기 전용): 이동체는 계속 돌고, 우주선은 경로를 따라 빨라지며 Goal로. 도착 + FINALE_HOLD 뒤 결과.
func _finale_step() -> void:
	_finale_age += 1
	var t := (frame + _finale_age) * DT
	for m in get_tree().get_nodes_in_group("sim_mover"):
		m.sim_tick(t)
	if not _finale_done:
		_finale_speed = finale.next_speed(_finale_speed, _finale_s, DT)
		_finale_s = minf(_finale_s + _finale_speed * DT, finale.length)
		var sm: Array = finale.sample(_finale_s)
		var dir: Vector2 = sm[1]
		ship.global_position = sm[0]
		ship.rotation = dir.angle()
		ship.velocity = dir * _finale_speed
		if finale.ship_thrusts():
			ship.set_booster(true, frame + _finale_age)
		else:
			ship.stop_booster()
		if _finale_s >= finale.length:
			_finale_done = true
			ship.velocity = Vector2.ZERO
			ship.stop_booster()
			_done_age_mark = _finale_age
	finale.set_progress(_finale_s, _finale_age, _finale_done)
	if _finale_done and _finale_age - _done_age_mark >= BodyClass.FINALE_HOLD:
		finale_active = false
		stage_cleared.emit(_finale_result[0], _finale_result[1])


func _finish() -> void:
	finished = true
	ship.stop_booster()


## Goal 그림을 실제 도착 판정에 맞춘다(사람 2026-12-08 "판정이 그림보다 크다" — 판정은 그대로, 그림만).
## 도착 = 중심 거리 ≤ Goal 반경(26) + 우주선 Reach(18) = 44. 우주선 그림은 옆으로 약 6, 앞코 약 17이라
## 바깥 링을 34(가운데쯤)로 그리면 "링에 닿는 순간 ≈ 도착"으로 보인다. goal.svg 바깥 링 반경 = 44(텍스처 px).
const GOAL_RING_VIS := 34.0
const GOAL_SVG_RING := 44.0


func _fit_goal_sprite() -> void:
	var sp := goal.get_node_or_null("Sprite") as Node2D
	if sp:
		sp.scale = Vector2.ONE * GOAL_RING_VIS / GOAL_SVG_RING


func _on_goal_area_entered(area: Area2D) -> void:
	if area == ship.reach:
		win()


## T161a 붕괴 블랙홀(sim_tick 뒤, 출발 전에도): 이 프레임 상태(피날레 진입 다음 프레임부터 진입 기준) →
## 지평선에 닿은 중력 천체(collapse_body()가 있는 것)를 삼킴: 그 프레임부터 모든 그룹에서 빠지고 Area 꺼짐. 그림은 COLLAPSE_SWALLOW_F 동안 끌려가며 작아짐.
## 피날레 중 흰 번짐 = Goal 거리. 시뮬 sim44 lay['collapse'](중력 첫 항 · BB 줄 삼킴 · 지평선 5 · 시간 초과 21).
func _apply_collapse() -> void:
	var holes := get_tree().get_nodes_in_group(COLLAPSE_GROUP)
	if holes.is_empty():
		return
	for o in get_tree().get_nodes_in_group("orange_hole"):  # T161d 끌리는 문 B: 이 프레임 자리(삼킴·중력·코어 판정 전)
		if o.has_method("is_pulled") and o.is_pulled():
			o.pull_update(frame)
	for h in holes:
		h.update_state(frame, finale_active and finale != null and finale.ride, _finale_enter_frame)
		for g in get_tree().get_nodes_in_group(Gravity.GROUP) + get_tree().get_nodes_in_group(COLLAPSE_PREY_GROUP):
			if g == h or not g.has_method("collapse_body") or _swallowed.has(g):
				continue
			var gp: Vector2 = g.global_position
			if gp.distance_to(h.global_position) - g.collapse_body() <= h.horizon:
				_swallow(g, h)
		# T161e 빨려 드는 혜성: 이번 프레임 지평선으로 그 주기 삼킴 · T161i 조석 거성: 물방울 꼬리 방향·길이
		for c in get_tree().get_nodes_in_group(COMET_GROUP) + get_tree().get_nodes_in_group(SUN_GROUP):
			if c.has_method("collapse_update"):
				c.collapse_update(h)
	if collapse_pull_on and finale_active and finale != null and finale.ride and not finished:
		_collapse_pull(holes[0])
	_collapse_surge(holes[0])
	for n in _swallowed.keys():
		var rec: Array = _swallowed[n]
		var t := clampf(float(frame - int(rec[0])) / BodyClass.COLLAPSE_SWALLOW_F, 0.0, 1.0)
		n.global_position = (rec[1] as Vector2).lerp(rec[3], t * 0.6)
		n.scale = (rec[2] as Vector2) * (1.0 - t)
		n.visible = t < 1.0
	if _whiteout == null:
		_whiteout = WHITEOUT_SCRIPT.new()
		add_child(_whiteout)
	if finale_active and not finished and goal != null:
		var h0: Node = holes[0]
		var gr := 26.0 + BodyClass.SHIP_REACH_RADIUS
		var d := ship.global_position.distance_to(goal.global_position)
		if frame - _finale_enter_frame >= roundi(float(h0.whiteout_after_seconds) * 60.0):
			var w := clampf(1.0 - (d - gr) / maxf(float(h0.whiteout_distance) - gr, 1.0), 0.0, 1.0)
			_whiteout.target = maxf(_whiteout.target, w)  # 마지막 접근에서 한 번 시작하면 줄지 않음(실패 = game_over가 0으로)


## T162a 층이 바뀔 때(_reset_layer): 붕괴 블랙홀을 이 본 맵 층(tess_layer / 2)의 시작 나이로 두고, 앞 층에서 삼킨 것을
## 제자리·그룹·Area로 되돌린다(다음 _apply_collapse가 새 나이로 다시 잼). 문(주황 블랙홀)은 층마다 따로라 숨긴 채로 둔다.
func _unswallow_layer() -> void:
	for h in get_tree().get_nodes_in_group(COLLAPSE_GROUP):
		if h.has_method("set_layer"):
			h.set_layer(tess_layer / 2)
	for n in _pulled.keys():  # 피날레 끌림 도중(층이 바뀌는 일은 없지만 같은 규약으로 되돌림)
		if is_instance_valid(n):
			var pr: Array = _pulled[n]
			_swallowed[n] = [0, pr[1], pr[2], Vector2.ZERO, pr[3], pr[4], pr[1], pr[6]]
	_pulled.clear()
	_pull_cands.clear()
	_pull_touched.clear()
	_pull_collected = false
	_pull_last = -1000
	for n in _swallowed.keys():
		if not is_instance_valid(n):
			continue
		var rec: Array = _swallowed[n]
		if rec.size() < 6 or (rec[4] as Array).has(&"orange_hole"):
			n.visible = false
			continue
		n.global_position = rec[6] if rec.size() > 6 else rec[1]
		n.scale = rec[2]
		n.rotation = rec[7] if rec.size() > 7 else n.rotation
		n.visible = true
		_show_viz(n, true)
		for grp in rec[4]:
			n.add_to_group(grp)
		for e in rec[5]:
			if is_instance_valid(e[0]):
				e[0].set_deferred("monitoring", e[1])
				e[0].set_deferred("monitorable", e[2])
	_swallowed.clear()
	collapse_swallow_frame = -1


func _swallow(g: Node, h: Node) -> void:
	var groups: Array = []
	var areas: Array = []
	_swallowed[g] = [frame, g.global_position, g.scale, h.global_position, groups, areas]
	if collapse_swallow_frame < 0:
		collapse_swallow_frame = frame
	for grp in g.get_groups():
		if not String(grp).begins_with("_"):
			groups.append(grp)
			g.remove_from_group(grp)
	for a in [g] + g.find_children("*", "Area2D", true, false):
		if a is Area2D:
			areas.append([a, a.monitoring, a.monitorable])
			a.set_deferred("monitoring", false)
			a.set_deferred("monitorable", false)


## INBOX 2026-12-28 01:20 ① 피날레 끌림(그림만, 150 설계 줄): 화면에 보이는 천체가 하나씩 붕괴 블랙홀로 떨어진다.
## 시작 순간 물리에서 떼므로(그룹·Area 끔) 그 뒤 우주선 길에 영향이 없다 — 그래서 우주선이 그 천체 영향 밖이고,
## 떨어지는 직선이 우주선에서 멀고, 피날레 요소면 우주선이 지나간 뒤에만 시작한다. 지평선에 닿으면 평소 삼킴 그림.
func _collapse_pull(h: Node) -> void:
	if not _pull_collected:
		_pull_collected = true
		_collect_pull_cands()
	var sp := ship.global_position
	var ti := _pull_touched.size()  # 피날레 요소는 순서대로만 "닿음"(고리라 뒤 요소 곁을 먼저 지나기도 함)
	if ti < finale.finale_path.size():
		var e := finale.get_node_or_null(finale.finale_path[ti]) as Node2D
		if e == null or e.global_position.distance_to(sp) < PULL_TOUCH:
			_pull_touched[ti] = true
	var hp: Vector2 = h.global_position
	for c in _pull_cands:
		var n: Node2D = c[0]
		if _pulled.has(n) or _swallowed.has(n) or not is_instance_valid(n):
			continue
		var p0 := n.global_position
		var d0 := p0.distance_to(hp)
		if d0 > float(h.gravity_radius) * PULL_REACH:
			continue
		var fi: int = c[1]
		if fi >= 0:
			var passed := _pull_touched.has(fi + 1) if fi + 1 < finale.finale_path.size() \
					else sp.distance_to(goal.global_position) < p0.distance_to(goal.global_position) * 0.5
			if not passed:
				continue
		if sp.distance_to(p0) < _pull_reach(n) + PULL_SHIP_CLEAR:
			continue
		if Geometry2D.get_closest_point_to_segment(sp, p0, hp).distance_to(sp) < PULL_LINE_CLEAR:
			continue
		if frame - _pull_last < PULL_GAP:
			break
		_pull_last = frame
		var det := _detach(n)
		_pulled[n] = [frame, p0, n.scale, det[0], det[1], d0, n.rotation]
		_show_viz(n, false)
	for n in _pulled.keys():
		var pr: Array = _pulled[n]
		var t := float(frame - int(pr[0]))
		var big: float = pr[5]
		var dur := 60.0 + 0.05 * big
		var e2 := minf(t / dur, 1.0)
		var p0: Vector2 = pr[1]
		n.global_position = p0.lerp(hp, e2 * e2)
		if n.has_method("collapse_update"):
			n.collapse_update(h)  # 조석 거성: 물방울 꼬리가 블랙홀 쪽으로 늘어남(돌리지 않음)
		else:
			n.rotation = float(pr[6]) + 0.004 * t * t / maxf(dur, 1.0)
		var body: float = n.collapse_body() if n.has_method("collapse_body") else 20.0
		if n.global_position.distance_to(hp) - body <= float(h.shown_body()) or e2 >= 1.0:  # 02:40: 커진 몸에 닿아도 삼킴 그림
			_swallowed[n] = [frame, n.global_position, pr[2], hp, pr[3], pr[4], p0, pr[6]]
			_pulled.erase(n)


## INBOX 2026-12-28 02:40 피날레 끝 몸체 급격히 커짐(그림만, 150 설계 줄): 피날레 경과 ≥ surge_after_seconds부터 surge_seconds 동안
## 1 − (1 − t)³으로 지평선 → 상한. 상한 = 우주선·Goal 쪽 그림 끝이 여유 밖 · 아직 물리에 남은 끌림 후보를 덮지 않음. 줄지 않음.
## 피날레 밖(층 바뀜·준비)이면 0, Goal 뒤(finished)는 그대로 둠(흰 번짐 → 크레딧), 실패는 game_over가 0으로.
func _collapse_surge(h: Node) -> void:
	if not h.has_method("set_surge"):
		return
	var riding: bool = finale_active and finale != null and finale.ride
	if finished:
		return
	var after: float = h.surge_after_seconds
	if not riding or after <= 0.0:
		if h.surge != 0.0:
			h.set_surge(0.0)
		_surge_start = -1
		return
	var age := frame - _finale_enter_frame
	if age < roundi(after * 60.0):
		return
	if _surge_start < 0:
		_surge_start = frame
	var hp: Vector2 = h.global_position
	var cap := INF
	var sp := ship.global_position
	cap = minf(cap, (sp.distance_to(hp) - SURGE_SHIP_GAP) / h.extent_factor(sp - hp))
	if goal != null:
		var gp := goal.global_position
		cap = minf(cap, (gp.distance_to(hp) - SURGE_GOAL_GAP) / h.extent_factor(gp - hp))
	for c in _pull_cands:
		var n: Node2D = c[0]
		if not is_instance_valid(n) or _pulled.has(n) or _swallowed.has(n):
			continue
		var body: float = n.collapse_body() if n.has_method("collapse_body") else 20.0
		cap = minf(cap, n.global_position.distance_to(hp) - body)
	var t := clampf(float(frame - _surge_start) / maxf(float(h.surge_seconds) * 60.0, 1.0), 0.0, 1.0)
	var s := 1.0 - pow(1.0 - t, 3.0)
	var hz: float = h.horizon
	var target := hz + (maxf(cap, hz) - hz) * s
	h.set_surge(minf(maxf(target, float(h.surge)), maxf(cap, hz)))


## 끌림 후보: 지금 보이는 천체(삼킬 수 있는 몸체 · 조석 거성 · 허리케인 · 지나온 문). 혜성(스스로 빨려 듦)·Goal·붕괴 블랙홀은 뺌.
func _collect_pull_cands() -> void:
	var fin_idx := {}
	for i in finale.finale_path.size():
		var e := finale.get_node_or_null(finale.finale_path[i])
		if e != null:
			fin_idx[e] = i
	for n in get_children():
		if not (n is Node2D) or n == ship or n == goal or n == finale or not (n as Node2D).is_visible_in_tree():
			continue
		if n.is_in_group(COLLAPSE_GROUP) or n.is_in_group(COMET_GROUP) or _swallowed.has(n):
			continue
		if n.has_method("collapse_body") or n.is_in_group(SUN_GROUP) or n.is_in_group("hurricane"):
			_pull_cands.append([n, int(fin_idx.get(n, -1))])


## 그 천체가 우주선에 닿을 수 있는 거리(중력 반경·몸체·코로나·위험 반경 중 큰 것).
func _pull_reach(n: Node) -> float:
	var r := 0.0
	if n.has_method("get_gravity_radius"):
		r = maxf(r, float(n.get_gravity_radius()))
	if n.has_method("collapse_body"):
		r = maxf(r, float(n.collapse_body()))
	for k in ["corona_radius", "ring_radius", "hazard_radius", "radius", "body_radius"]:
		var v = n.get(k)
		if v is float or v is int:
			r = maxf(r, float(v) * (2.0 if k == "radius" else 1.0))
	if "size" in n and n.get("size") is Vector2:
		r = maxf(r, (n.get("size") as Vector2).length() * 0.5)
	if "length" in n and (n.get("length") is float or n.get("length") is int):
		r = maxf(r, float(n.get("length")) * 0.5)
	return r


## 물리에서 뗌(삼킴과 같은 방식): 이름 없는 그룹을 빼고 Area를 끔. [그룹, Area 기록]을 돌려줌.
func _detach(g: Node) -> Array:
	var groups: Array = []
	var areas: Array = []
	for grp in g.get_groups():
		if not String(grp).begins_with("_"):
			groups.append(grp)
			g.remove_from_group(grp)
	for a in [g] + g.find_children("*", "Area2D", true, false):
		if a is Area2D:
			areas.append([a, a.monitoring, a.monitorable])
			a.set_deferred("monitoring", false)
			a.set_deferred("monitorable", false)
	return [groups, areas]


## 그 천체의 중력장 점선(GravityViz 자식)을 보이기/숨기기 — 떼어 낸 천체는 중력이 없으니 숨긴다.
func _show_viz(n: Node, on: bool) -> void:
	for c in n.get_children():
		if c.name.begins_with("GravityViz") and c is CanvasItem:
			(c as CanvasItem).visible = on
