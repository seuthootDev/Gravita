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
## 전역 시뮬레이션 속도(T13b 사람 플레이 테스트: 0.5배 슬로모션). 화면·입력은 60Hz 그대로, 시뮬 시간 간격만 줄인다.
## 궤도 모양은 같고 실제 시간으로 2배 느리다. 연료·sim_time·이동체는 모두 시뮬 초 기준이다.
const SIM_SPEED := 0.5
const SIM_DT := DT * SIM_SPEED

@export var stage_id := ""
@export var display_name := ""
@export var fuel_seconds := 5.0
## 맵 밖 판정 기준. 실제 판정은 bounds_margin만큼 넓힌 사각형 밖.
@export var world_bounds := Rect2(0, 0, 2304, 648)
@export var bounds_margin := 160.0
## [start, end, start, end, ...] 물리 프레임(start 포함, end 제외).
@export var solution_thrust := PackedInt32Array()
## 해법의 출발 프레임. 리플레이는 이 프레임에 자동 출발한다. 추진 프레임은 스테이지 로드부터 센 절대 프레임이다.
@export var launch_frame := 0
## 우주선 속도 상한. Stage 1~5는 820. 블랙홀 가속 스테이지에서만 올린다.
@export var max_speed := 820.0

@onready var ship: CharacterBody2D = $Ship
@onready var goal: Area2D = $Goal

var sim_time := 0.0
var frame := 0
var finished := false
var launched := false
## 출발한 순간의 sim_time. 출발 전 정지 이동체(DriftObstacle.freeze_until_launch)가 쓴다.
var launch_sim_time := 0.0
## 비행 중 StarPickup에 닿았는가. 먹은 채로 Goal에 닿아야 별이 기록된다.
var star_collected := false
var input: ThrustInput = ThrustInput.keyboard()


func _ready() -> void:
	add_to_group("stage")
	if GameState.replay_mode:
		input = ThrustInput.replay(solution_thrust, launch_frame)
	if stage_id != "":
		GameState.current_stage_id = stage_id
	ship.set_fuel(fuel_seconds)
	ship.max_speed = max_speed
	ship.hold()
	goal.body_entered.connect(_on_goal_body_entered)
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
			a += g.get_gravity_accel(ship.global_position)
		ship.add_external_accel(a)
		ship.sim_step(SIM_DT, thrust, frame)
		if not world_bounds.grow(bounds_margin).has_point(ship.global_position):
			game_over("MAP_OUT")
	frame += 1
	sim_time = frame * SIM_DT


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
	launch_sim_time = sim_time
	ship.release()
	stage_launched.emit()
	# 출발 순간 이미 겹쳐 있던 Area(장애물·행성·Goal·웜홀)는 body_entered를 다시 보내지 않으므로 직접 알린다.
	for area in find_children("*", "Area2D", true, false):
		if finished:
			break
		var ar := area as Area2D
		if ar.monitoring and ar.overlaps_body(ship):
			ar.body_entered.emit(ship)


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


func _on_goal_body_entered(body: Node) -> void:
	if body == ship:
		win()
