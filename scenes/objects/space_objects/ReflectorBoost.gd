extends "res://scenes/objects/space_objects/Reflector.gd"

## 가속 반사판(T136a, 반사판의 강화판): 판정·반사 방향은 반사판과 같고, 튕긴 뒤 속도 × REFLECTOR_BOOST(1.2) 뒤
## 우주선 max_speed로 자른다(스테이지 상한 그대로). 능력 무효 아이템이 걸리면 원본 반사판(× REFLECTOR_DAMP).
## 중력원이 아니라 그룹 item_target으로 HUD 대상에 잡힌다(능력 무효만 맞음 — GameState.item_fits).
## 시뮬 sim34 `refl` 항목 boost=True와 같은 식.

const ITEM_GROUP := "item_target"  # StageBase.ITEM_TARGET_GROUP

var ability_on := true:
	set(value):
		ability_on = value
		_tint()

## ItemMark·HUD 클릭 크기(중력원의 body_radius와 같은 자리).
var body_radius := 30.0


func _ready() -> void:
	super._ready()
	add_to_group(ITEM_GROUP)
	body_radius = maxf(30.0, length * 0.3)
	_tint()


func is_ability_object() -> bool:
	return true


func _bounce_out(v: Vector2, ship: Node2D) -> Vector2:
	if not ability_on:
		return super._bounce_out(v, ship)
	var out := v * BodyClass.REFLECTOR_BOOST
	var vmax: float = ship.max_speed
	if out.length() > vmax:
		out = out.normalized() * vmax
	return out


## 능력 무효면 금색 테두리 그림을 원본 반사판 색으로 내린다(그림만).
func _tint() -> void:
	var sprite := get_node_or_null("Sprite2D") as Sprite2D
	if sprite:
		sprite.modulate = Color(1, 1, 1) if ability_on else Color(0.7, 0.75, 0.85)
