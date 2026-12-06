@tool
extends Node2D

## 가스 구름(T42, 단원 4). 중력·충돌 없음. 우주선 중심이 radius 안에 있는 동안 우주선·부스터 불꽃·전기 불꽃을 숨긴다
## (StageBase._apply_abilities가 출발 뒤 매 프레임 hides()로 판정, 시뮬 sim12 `clouds`와 같은 식). 연료 바·HUD는 보인다.
## 그림은 반투명 안개라 아래의 별·Goal이 비친다. 구름 안·아래에 충돌 대상을 두지 않는다(PLAN 4차 공통 기준).
## ability_on=false(능력 무효 아이템)면 숨기지 않고, 안개가 옅어진다(구름이 "꺼졌다"가 보이게).

const GROUP := "gas_cloud"
## 아이템을 걸 수 있는 중력원 밖의 노드(HUD 대상·StageBase.arm_item).
const ITEM_GROUP := "item_target"
## gas_cloud.svg의 숨김 원 반경(viewBox 256, 중심 128).
const SVG_RADIUS := 100.0
const C_MIST := Color(0.72, 0.68, 0.9)
const PUFFS := 9

## 숨김 판정 원 반경(px). 그림 scale도 이것으로 정한다.
@export var radius := 100.0:
	set(value):
		radius = value
		_fit()

var ability_on := true:
	set(value):
		ability_on = value
		_fit()
		queue_redraw()

## ItemMark·HUD 클릭 크기(중력원의 body_radius와 같은 자리).
var body_radius := 100.0
var _t := 0.0


func _ready() -> void:
	_fit()
	if Engine.is_editor_hint():
		return
	add_to_group(GROUP)
	add_to_group(ITEM_GROUP)
	add_to_group("sim_mover")


func _fit() -> void:
	body_radius = radius
	var s := get_node_or_null("Sprite") as Sprite2D
	if s:
		s.scale = Vector2.ONE * (radius / SVG_RADIUS)
		s.modulate.a = 1.0 if ability_on else 0.35


func is_ability_object() -> bool:
	return true


## 우주선 중심이 구름 안인가. 능력이 꺼졌으면 늘 false.
func hides(world_pos: Vector2) -> bool:
	return ability_on and world_pos.distance_to(global_position) < radius


func sim_tick(t: float) -> void:
	_t = t
	queue_redraw()


## 흐르는 안개: 구름 가장자리를 따라 천천히 도는 옅은 덩어리(그림 위에 겹침). 판정과 무관.
func _draw() -> void:
	if not ability_on:
		return
	for i in PUFFS:
		var a := i * TAU / PUFFS + _t * 0.12
		var r := radius * (0.62 + 0.14 * sin(_t * 0.5 + i * 2.1))
		var c := Vector2.RIGHT.rotated(a) * r
		var pr := radius * (0.26 + 0.05 * sin(_t * 0.7 + i))
		draw_circle(c, pr, Color(C_MIST, 0.16))
		draw_circle(c, pr * 0.6, Color(C_MIST, 0.12))
