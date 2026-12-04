extends Node2D

## 모든 스테이지의 루트. 결정적 시뮬레이션 루프의 주인이다.
## 준비 단계(launched=false)에서 시작한다: 세계(frame, sim_time, sim_mover)는 돌고 우주선은 멈춰 있다.
## 프레임 순서: (리플레이면 launch_frame에 launch()) → 입력 → sim_mover.sim_tick(sim_time)
##   → [출발 후에만] gravity_source 합산 → ship.sim_step → 맵 밖 검사 → frame++.
## 충돌·Goal은 Area2D 시그널(물리 서버 스텝 뒤)로 game_over()/win()에 들어온다. 출발 전에는 무시한다.

signal stage_cleared(star: bool, fuel_ratio: float)
signal stage_failed(reason: String)
signal stage_launched

const DT := 1.0 / 60.0
## ship_contact(ship, frame)를 가진 노드 그룹(T23). 출발 뒤 ship.sim_step 바로 다음, 맵 밖 검사 전에 부른다.
const CONTACT_GROUP := "ship_contact"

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


func _ready() -> void:
	add_to_group("stage")
	if GameState.replay_mode:
		input = ThrustInput.replay(solution_thrust, launch_frame)
	if stage_id != "":
		GameState.current_stage_id = stage_id
	ship.set_fuel(fuel_seconds)
	ship.max_speed = max_speed
	ship.hold()
	if not GameState.replay_mode and stage_id != "":
		items = GameState.armed_items(stage_id)
	_rebuild_item_mult()
	# Goal은 우주선 몸(선체)이 아니라 Reach Area를 본다(T15c: 선체만 줄이고 유리한 판정은 그대로).
	goal.collision_mask = BodyClass.REACH_LAYER
	goal.area_entered.connect(_on_goal_area_entered)
	_setup_camera_limits()


func _setup_camera_limits() -> void:
	var cam := ship.get_node_or_null("Camera2D") as Camera2D
	if not cam:
		return
	cam.limit_left = int(world_bounds.position.x)
	cam.limit_top = int(world_bounds.position.y)
	cam.limit_right = int(world_bounds.position.x + world_bounds.size.x)
	cam.limit_bottom = int(world_bounds.position.y + world_bounds.size.y)


func _physics_process(_delta: float) -> void:
	if finished:
		return
	if not launched and input.should_launch(frame):
		launch()
	var thrust := launched and input.is_thrusting(frame)
	for m in get_tree().get_nodes_in_group("sim_mover"):
		m.sim_tick(sim_time)
	if launched:
		var a := Vector2.ZERO
		for g in get_tree().get_nodes_in_group(Gravity.GROUP):
			a += g.get_gravity_accel(ship.global_position) * float(_item_mult.get(g, 1.0))
		ship.add_external_accel(a)
		_record_thrust(thrust and ship.fuel_remaining > 0.0)
		ship.sim_step(DT, thrust, frame)
		# 우주선을 직접 바꾸는 오브젝트(반사판·충전 정거장, T23)는 Area 시그널 지연 없이 여기서 판정한다.
		for c in get_tree().get_nodes_in_group(CONTACT_GROUP):
			c.ship_contact(ship, frame)
		peak_speed = maxf(peak_speed, ship.velocity.length())
		if not world_bounds.grow(bounds_margin).has_point(ship.global_position):
			game_over("MAP_OUT")
	frame += 1
	sim_time = frame * DT


func _unhandled_input(event: InputEvent) -> void:
	if GameState.replay_mode:
		return
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo:
		return
	if k.keycode == KEY_ENTER or k.keycode == KEY_KP_ENTER:
		launch()
	elif k.keycode == KEY_R:
		GameState.restart_stage()
	elif k.keycode == KEY_ESCAPE:
		GameState.goto_stage_select()


## 준비 단계를 끝내고 출발한다. 두 번째 호출과 결과가 난 뒤의 호출은 무시한다.
func launch() -> void:
	if launched or finished:
		return
	launched = true
	launched_at_frame = frame
	ship.release()
	peak_speed = ship.velocity.length()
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
	if launched or finished or not _is_gravity_target(path):
		return false
	if not GameState.arm_item(stage_id, path, item):
		return false
	items[path] = item
	_rebuild_item_mult()
	return true


func disarm_item(path: String) -> void:
	if launched or finished:
		return
	GameState.disarm_item(stage_id, path)
	items.erase(path)
	_rebuild_item_mult()


func _is_gravity_target(path: String) -> bool:
	var n := get_node_or_null(path)
	return n != null and n.is_in_group(Gravity.GROUP)


func _rebuild_item_mult() -> void:
	_item_mult = {}
	for p in items:
		if _is_gravity_target(p):
			_item_mult[get_node(p)] = GameState.item_mult(items[p])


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
	if not launched or finished or star_collected:
		return false
	star_collected = true
	return true


func game_over(reason: String) -> void:
	if finished or not launched:
		return
	_finish()
	stage_failed.emit(reason)


func win() -> void:
	if finished or not launched:
		return
	_finish()
	var ratio := fuel_ratio()
	GameState.record_clear(stage_id, star_collected, ratio)
	stage_cleared.emit(star_collected, ratio)


func _finish() -> void:
	finished = true
	ship.stop_booster()


func _on_goal_area_entered(area: Area2D) -> void:
	if area == ship.reach:
		win()
