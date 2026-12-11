extends Node2D

## 충전 정거장(T23): 우주선이 지나가면(중심 거리 < CHARGER_RADIUS + 우주선 Reach) 연료를 지급량 × CHARGER_RATIO만큼
## 채운다(상한 지급량). 한 판에 한 번. 은하수 길을 타는 중에도 준다(T96w, 시뮬 sim27). StageBase가 출발 뒤 매 프레임 ship.sim_step 바로 다음에 ship_contact()를 부른다
## (Area 지연 없음, 시뮬 sim11과 같은 식). 쓰고 나면 빈 그림(charger_empty.svg)으로 바뀐다.

@export var empty_texture: Texture2D

var used := false
@onready var _sprite: Sprite2D = get_node_or_null("Sprite2D")
var _base_scale := Vector2.ONE


func _ready() -> void:
	add_to_group("ship_contact")  # StageBase.CONTACT_GROUP
	add_to_group("ride_contact")  # StageBase.RIDE_CONTACT_GROUP — 은하수 길 위에서도 급유(T96w)
	add_to_group("sim_mover")
	if _sprite:
		_base_scale = _sprite.scale


func ship_contact(ship: Node2D, _frame: int) -> void:
	if used:
		return
	if ship.global_position.distance_to(global_position) >= BodyClass.CHARGER_RADIUS + BodyClass.SHIP_REACH_RADIUS:
		return
	used = true
	ship.fuel_remaining = minf(ship.fuel_max, ship.fuel_remaining + ship.fuel_max * BodyClass.CHARGER_RATIO)
	if _sprite and empty_texture:
		_sprite.texture = empty_texture


func sim_tick(t: float) -> void:
	if _sprite:
		# 찬 상태는 천천히 맥동, 빈 상태는 멈춤.
		_sprite.scale = _base_scale * (1.0 + (0.0 if used else 0.05 * sin(t * 3.0)))
