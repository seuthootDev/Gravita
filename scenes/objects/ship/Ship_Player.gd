extends CharacterBody2D

## 플레이어 우주선. 스스로 움직이지 않는다: StageBase가 물리 프레임마다 sim_step()을 호출한다.
## 막히는 충돌체가 없으므로 move_and_slide 대신 위치를 직접 적분한다(결정성).

@export var initial_velocity := Vector2.ZERO
@export var thrust_accel := 130.0
@export var max_speed := 410.0

## StageBase가 fuel_seconds로 덮어쓴다.
@export var fuel_max := 10.0
var fuel_remaining := 10.0

@onready var booster_sprite: Sprite2D = $BoosterSprite
## Goal·별·웜홀이 보는 판정(T15c). 위험물은 몸(BodyCollision = 선체)만 본다.
@onready var reach: Area2D = $Reach

var accel_external := Vector2.ZERO
## 가스 구름 안(T42): 선체·불꽃·전기 불꽃을 숨긴다(보이기만, set_cloaked).
var cloaked := false
var _sparks: Node2D = null
var _shield: Node2D = null
var _lock: Node2D = null
var _ice: Node2D = null
var _cap: Node2D = null
## 최고 속도에 닿은 프레임인가(HUD·SpeedCap이 읽는다, 보이기만). cap_level은 깜빡이지 않게 천천히 꺼진다.
var at_cap := false
var cap_level := 0.0
const CAP_FADE := 1.0 / 12.0
const SHIELD_PASS_Z := 4
var shield_color := Color("#A9B3FF")  # 외계 친구가 막으면 StageBase가 그 색으로 바꾼다
var _booster_base_scale := Vector2.ONE
## 은하수 길(T64): 탄 레일(MilkyWay, 없으면 null), 길 위 거리(px)·속력(px/초).
var riding: Node2D = null
var ride_s := 0.0
var ride_speed := 0.0
## 구조 캡슐을 끄는 동안 추진 가속 배율(T118a, StageBase가 RESCUE_THRUST로 바꿈). 중력 가속은 그대로.
var tow_mult := 1.0


func _ready() -> void:
	add_to_group("player")
	velocity = initial_velocity
	rotation = 0.0
	fuel_remaining = fuel_max
	_booster_base_scale = booster_sprite.scale
	GameState.Skins.dress($ShipSprite, booster_sprite, GameState.skins())  # 보기만(리플레이는 늘 기본)
	_set_hull_capsule($BodyCollision)
	_set_circle($Reach/ReachShape, BodyClass.SHIP_REACH_RADIUS)


## 선체 캡슐: CapsuleShape2D는 세로(y)축이라 90° 돌려 앞코-꼬리(x)축에 맞춘다.
func _set_hull_capsule(col: CollisionShape2D) -> void:
	var cap := CapsuleShape2D.new()
	cap.radius = BodyClass.SHIP_HULL_RADIUS
	cap.height = BodyClass.SHIP_HULL_LENGTH
	col.shape = cap
	col.position = Vector2(BodyClass.SHIP_HULL_OFFSET_X, 0.0)
	col.rotation = PI / 2.0


func _set_circle(col: CollisionShape2D, r: float) -> void:
	var circle := CircleShape2D.new()
	circle.radius = r
	col.shape = circle


## 준비 단계: 출발 위치에 멈춰 있고, 앞으로 날아갈 방향(initial_velocity)을 바라본다.
func hold() -> void:
	velocity = Vector2.ZERO
	accel_external = Vector2.ZERO
	if initial_velocity.length_squared() > 1.0:
		rotation = initial_velocity.angle()
	stop_booster()


## 출발: 이 프레임부터 initial_velocity로 날기 시작한다.
func release() -> void:
	velocity = initial_velocity


func set_fuel(seconds: float) -> void:
	fuel_max = seconds
	fuel_remaining = seconds


func add_external_accel(a: Vector2) -> void:
	accel_external += a


func fuel_ratio() -> float:
	if fuel_max <= 0.0:
		return 0.0
	return clampf(fuel_remaining / fuel_max, 0.0, 1.0)


## 한 물리 프레임 진행. 추진 방향은 항상 현재 진행 방향(rotation)이다.
func sim_step(dt: float, thrust_requested: bool, frame: int) -> void:
	var thrusting := thrust_requested and fuel_remaining > 0.0
	if thrusting:
		fuel_remaining = maxf(0.0, fuel_remaining - dt)

	var a := accel_external
	accel_external = Vector2.ZERO
	if thrusting:
		a += Vector2.RIGHT.rotated(rotation) * (thrust_accel * tow_mult)

	velocity += a * dt
	at_cap = velocity.length() > max_speed
	if at_cap:
		velocity = velocity.normalized() * max_speed
	# 속도가 거의 0이면 회전을 유지한다(재시작 직후 스냅 방지).
	if velocity.length_squared() > 1.0:
		rotation = velocity.angle()
	position += velocity * dt

	_show_cap(thrusting)
	_update_booster(thrusting, frame)


## 은하수 길 탑승(T64, MilkyWay.ship_contact가 부른다): 입구 점으로 옮기고 지금 속력 그대로 길 방향을 본다.
func board(rail: Node2D) -> void:
	riding = rail
	ride_s = 0.0
	ride_speed = velocity.length()
	var sm: Array = rail.sample(0.0)
	position = sm[0]
	velocity = sm[1] * ride_speed
	rotation = (sm[1] as Vector2).angle()


## 길 위 한 프레임(StageBase가 sim_step 대신 부른다). 중력 없음, 추진 = 속력만(상한 max_speed).
## 끝을 넘으면 끝 점 + 접선 × 남은 거리, 속도 = 접선 × 속력으로 내린다(시뮬 sim15와 같은 식).
func ride_step(dt: float, thrust_requested: bool, frame: int) -> void:
	var thrusting := thrust_requested and fuel_remaining > 0.0
	accel_external = Vector2.ZERO
	if thrusting:
		fuel_remaining = maxf(0.0, fuel_remaining - dt)
		ride_speed = minf(ride_speed + (thrust_accel * tow_mult) * dt, max_speed)
	ride_s += ride_speed * dt
	var rail := riding
	var dir: Vector2
	if ride_s >= rail.length:
		dir = rail.end_dir()
		position = rail.end_point() + dir * (ride_s - rail.length)
		riding = null
	else:
		var sm: Array = rail.sample(ride_s)
		position = sm[0]
		dir = sm[1]
	velocity = dir * ride_speed
	rotation = dir.angle()
	at_cap = ride_speed >= max_speed
	_show_cap(thrusting)
	_update_booster(thrusting, frame)


func _update_booster(on: bool, frame: int) -> void:
	booster_sprite.visible = on and not cloaked
	if on:
		# 물리 프레임 기반 깜빡임(결정적).
		var k := 1.0 + 0.12 * sin(frame * 1.7) + 0.06 * sin(frame * 4.3)
		booster_sprite.scale = Vector2(_booster_base_scale.x * k, _booster_base_scale.y * (2.0 - k))
		booster_sprite.modulate.a = 0.85 + 0.15 * sin(frame * 2.9)
		if at_cap:  # 더 빨라지지 않는 추진: 불꽃이 짧고 흐리다
			booster_sprite.scale *= Vector2(0.6, 0.8)
			booster_sprite.modulate.a *= 0.55


## 최고 속도 표시(2026-12-31, 보이기만): SpeedCap 참고.
func _show_cap(thrusting: bool) -> void:
	cap_level = 1.0 if at_cap else maxf(0.0, cap_level - CAP_FADE)
	if _cap == null:
		if cap_level <= 0.0:
			return
		_cap = Node2D.new()
		_cap.set_script(preload("res://scenes/objects/ship/SpeedCap.gd"))
		_cap.z_index = 1
		add_child(_cap)
	_cap.set_state(0.0 if cloaked else cap_level, at_cap and thrusting)


func _clear_cap() -> void:
	at_cap = false
	cap_level = 0.0
	if _cap:
		_cap.set_state(0.0, false)


## 피날레(T85) 자동 비행 연출: 연료와 상관없이 불꽃만 켠다.
func set_booster(on: bool, frame: int) -> void:
	_clear_cap()
	_update_booster(on, frame)


func stop_booster() -> void:
	booster_sprite.visible = false


## 능력 행성 연출(T30, 보이기만): 서리 영역 안이면 선체가 하늘빛으로 밝아지고, 열이 오를수록 붉어진다.
## T42: 자기장 영역 안이면 선체 둘레에 전기 불꽃(MagSparks, frame 기준).
func show_ability(frost: bool, heat: float, mag := false, frame := 0) -> void:
	var c := Color.WHITE.lerp(Color(1.0, 0.32, 0.22), clampf(heat, 0.0, 1.0) * 0.85)
	if frost:
		c = c * Color(0.8, 1.1, 1.35)
	$ShipSprite.modulate = c
	if mag and _sparks == null:
		_sparks = Node2D.new()
		_sparks.set_script(preload("res://scenes/objects/ship/MagSparks.gd"))
		_sparks.z_index = 1
		add_child(_sparks)
	if _sparks:
		_sparks.visible = mag and not cloaked
		if mag:
			_sparks.frame = frame


## TGF 추진 잠김(T80, 보이기만): frames_left > 0 이면 선체 둘레에 남은 잠김 호(TgfLock, frame 기준).
func show_lock(frames_left: int, frame: int) -> void:
	if frames_left <= 0 and _lock == null:
		return
	if _lock == null:
		_lock = Node2D.new()
		_lock.set_script(preload("res://scenes/objects/ship/TgfLock.gd"))
		_lock.z_index = 1
		add_child(_lock)
	_lock.visible = frames_left > 0 and not cloaked
	if frames_left > 0:
		_lock.set_state(frames_left, frame)


## 빙결탄(T110b, 보이기만): frames_left > 0 이면 선체를 덮는 연청 육각 얼음 껍질 + 남은 멈춤 호(IceShell, frame 기준).
func show_freeze(frames_left: int, frame: int) -> void:
	if frames_left <= 0 and _ice == null:
		return
	if _ice == null:
		_ice = Node2D.new()
		_ice.set_script(preload("res://scenes/objects/ship/IceShell.gd"))
		_ice.z_index = 1
		add_child(_ice)
	_ice.visible = frames_left > 0 and not cloaked
	if frames_left > 0:
		_ice.set_state(frames_left, frame)


## 보호막 아이템(T56, 보이기만): state = StageBase.Shield 값, frame = 스테이지 물리 프레임(연출 시계), break_frame = 깨진 프레임.
func show_shield(state: int, frame: int, break_frame: int) -> void:
	if _shield == null:
		if state == 0:
			return
		_shield = Node2D.new()
		_shield.set_script(preload("res://scenes/objects/ship/ShieldBubble.gd"))
		_shield.z_index = 1
		add_child(_shield)
	_shield.visible = state != 0 and not cloaked
	_shield.color = shield_color
	_shield.set_state(state, frame, break_frame)
	# 깨진 보호막으로 몸체를 통과하는 동안은 우주선을 천체 위에 그린다(행성 그림에 가려 "사라진" 것처럼 보이지 않게).
	z_index = SHIELD_PASS_Z if state == 2 else 0


## 가스 구름(T42): 안에 있는 동안 선체·불꽃·전기 불꽃을 숨긴다. 판정·물리와 무관.
func set_cloaked(on: bool) -> void:
	if cloaked == on:
		return
	cloaked = on
	$ShipSprite.visible = not on
	if on:
		booster_sprite.visible = false
		if _sparks:
			_sparks.visible = false


## 중력 렌즈(T97): 그림(선체·불꽃·전기 불꽃·잠김·보호막)만 월드 벡터 world_off만큼 옮겨 그린다.
## 충돌체·Reach·카메라는 그대로(판정은 실제 자리). 회전이 매 프레임 바뀌므로 StageBase가 매 프레임 부른다.
var lens_offset := Vector2.ZERO
const BOOSTER_POS := Vector2(-31, 0)


## turn = 그림 머리 회전(rad, 아인슈타인 링 2026-12-24 — 그림만 돌고 실제 진행 방향·판정은 그대로).
var lens_turn := 0.0


func set_lens_offset(world_off: Vector2, turn := 0.0) -> void:
	if world_off == Vector2.ZERO and lens_offset == Vector2.ZERO and turn == 0.0 and lens_turn == 0.0:
		return
	lens_offset = world_off
	lens_turn = turn
	var local := world_off.rotated(-rotation)
	$ShipSprite.position = local
	$ShipSprite.rotation = turn
	booster_sprite.position = BOOSTER_POS.rotated(turn) + local
	booster_sprite.rotation = turn
	for n in [_sparks, _lock, _ice, _shield]:
		if n:
			n.position = local
			n.rotation = turn


## 아인슈타인 링(T151b) 둘째 상: on이면 우주선 그림 전체(선체·불꽃·전기 불꽃·잠김·얼음·보호막)를 같은 상태로 world_off 자리에 하나 더 그린다.
## 첫 상과 다른 점은 없다(진짜 표시 없음). 덮개 그림은 get_parent().rotation을 보므로 복사본도 우주선 바로 아래 자식이다.
## set_lens_offset 다음에 부른다. 판정·물리와 무관.
var _ghosts := {}
var ghost_on := false  # 둘째 상이 보이는가 + 첫 상에서 떨어진 거리(월드) — Pet.gd가 본다
var ghost_shift := Vector2.ZERO


func set_ghost(on: bool, world_off: Vector2, _turn := 0.0) -> void:
	ghost_on = on
	ghost_shift = world_off - lens_offset
	if not on:
		for g in _ghosts.values():
			g.visible = false
		return
	var d := (world_off - lens_offset).rotated(-rotation)
	for src: Node2D in [booster_sprite, $ShipSprite, _sparks, _lock, _ice, _shield]:
		if src == null:
			continue
		var g: Node2D = _ghosts.get(src)
		if g == null:
			g = src.duplicate()
			_ghosts[src] = g
			add_child(g)
		for p in src.get_property_list():
			if p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE:
				g.set(p.name, src.get(p.name))
		g.visible = src.visible
		g.modulate = src.modulate
		g.scale = src.scale
		g.position = src.position + d
		g.rotation = src.rotation
		g.queue_redraw()


## 과열 폭발(T30): 선체를 숨기고 폭발 연출을 붙인다. 결과가 난 뒤에만 부른다.
func explode() -> void:
	stop_booster()
	$ShipSprite.visible = false
	set_ghost(false, Vector2.ZERO)
	var burst := Node2D.new()
	burst.set_script(preload("res://scenes/objects/ship/HeatBurst.gd"))
	add_child(burst)
