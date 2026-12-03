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
var _booster_base_scale := Vector2.ONE


func _ready() -> void:
	add_to_group("player")
	velocity = initial_velocity
	rotation = 0.0
	fuel_remaining = fuel_max
	_booster_base_scale = booster_sprite.scale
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
		a += Vector2.RIGHT.rotated(rotation) * thrust_accel

	velocity += a * dt
	if velocity.length() > max_speed:
		velocity = velocity.normalized() * max_speed
	# 속도가 거의 0이면 회전을 유지한다(재시작 직후 스냅 방지).
	if velocity.length_squared() > 1.0:
		rotation = velocity.angle()
	position += velocity * dt

	_update_booster(thrusting, frame)


func _update_booster(on: bool, frame: int) -> void:
	booster_sprite.visible = on
	if on:
		# 물리 프레임 기반 깜빡임(결정적).
		var k := 1.0 + 0.12 * sin(frame * 1.7) + 0.06 * sin(frame * 4.3)
		booster_sprite.scale = Vector2(_booster_base_scale.x * k, _booster_base_scale.y * (2.0 - k))
		booster_sprite.modulate.a = 0.85 + 0.15 * sin(frame * 2.9)


func stop_booster() -> void:
	booster_sprite.visible = false
