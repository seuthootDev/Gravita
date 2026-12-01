extends Node2D

## 모든 스테이지의 루트. 결정적 시뮬레이션 루프의 주인이다.
## 프레임 순서: 입력 → sim_mover.sim_tick(sim_time) → gravity_source 합산 → ship.sim_step → 맵 밖 검사 → frame++.
## 충돌·Goal은 Area2D 시그널(물리 서버 스텝 뒤)로 game_over()/win()에 들어온다.

signal stage_cleared(stars: int, fuel_ratio: float)
signal stage_failed(reason: String)

const DT := 1.0 / 60.0

@export var stage_id := ""
@export var display_name := ""
@export var fuel_seconds := 5.0
## 맵 밖 판정 기준. 실제 판정은 bounds_margin만큼 넓힌 사각형 밖.
@export var world_bounds := Rect2(0, 0, 2304, 648)
@export var bounds_margin := 160.0
## [2성 최소 남은 연료 비율, 3성 최소 남은 연료 비율]. 클리어하면 최소 1성.
@export var star_thresholds := PackedFloat32Array([0.15, 0.35])
## [start, end, start, end, ...] 물리 프레임(start 포함, end 제외).
@export var solution_thrust := PackedInt32Array()

@onready var ship: CharacterBody2D = $Ship
@onready var goal: Area2D = $Goal

var sim_time := 0.0
var frame := 0
var finished := false
var input: ThrustInput = ThrustInput.keyboard()


func _ready() -> void:
	add_to_group("stage")
	if GameState.replay_mode:
		input = ThrustInput.replay(solution_thrust)
	if stage_id != "":
		GameState.current_stage_id = stage_id
	ship.set_fuel(fuel_seconds)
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
	var thrust := input.is_thrusting(frame)
	for m in get_tree().get_nodes_in_group("sim_mover"):
		m.sim_tick(sim_time)
	var a := Vector2.ZERO
	for g in get_tree().get_nodes_in_group(Gravity.GROUP):
		a += g.get_gravity_accel(ship.global_position)
	ship.add_external_accel(a)
	ship.sim_step(DT, thrust, frame)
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
	if k.keycode == KEY_R:
		GameState.restart_stage()
	elif k.keycode == KEY_ESCAPE:
		GameState.goto_stage_select()


func fuel_ratio() -> float:
	return ship.fuel_ratio()


func stars_for(ratio: float) -> int:
	var s := 1
	if star_thresholds.size() > 0 and ratio >= star_thresholds[0]:
		s = 2
	if star_thresholds.size() > 1 and ratio >= star_thresholds[1]:
		s = 3
	return s


func game_over(reason: String) -> void:
	if finished:
		return
	_finish()
	stage_failed.emit(reason)


func win() -> void:
	if finished:
		return
	_finish()
	var ratio := fuel_ratio()
	var stars := stars_for(ratio)
	GameState.record_clear(stage_id, stars, ratio)
	stage_cleared.emit(stars, ratio)


func _finish() -> void:
	finished = true
	ship.stop_booster()


func _on_goal_body_entered(body: Node) -> void:
	if body == ship:
		win()
