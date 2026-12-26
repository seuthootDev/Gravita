extends "res://scenes/objects/space_objects/Reflector.gd"

## 가속 반사판(T136a, 반사판의 강화판): 판정·반사 방향은 반사판과 같고, 튕긴 뒤 속도 × REFLECTOR_BOOST(1.2) 뒤
## 우주선 max_speed로 자른다(스테이지 상한 그대로). 능력 무효 아이템이 걸리면 원본 반사판(× REFLECTOR_DAMP).
## 중력원이 아니라 그룹 item_target으로 HUD 대상에 잡힌다(능력 무효만 맞음 — GameState.item_fits).
## 시뮬 sim34 `refl` 항목 boost=True와 같은 식.

const ITEM_GROUP := "item_target"  # StageBase.ITEM_TARGET_GROUP
const PREY_GROUP := "collapse_prey"  # StageBase.COLLAPSE_PREY_GROUP (T161b)
const HYPER_TEX := preload("res://assets/svg/space/reflector_hyper.svg")

## 초가속 반사판(T161b, 150 초강화판): 튕긴 뒤 × REFLECTOR_HYPER(1.4), 판 길이 × REFLECTOR_HYPER_LEN(1.25), 검은 판 + 주황 테두리.
## 능력 무효면 원본 반사판(× REFLECTOR_DAMP, 길이 × 1). 붕괴 블랙홀에 닿으면 삼켜짐(그룹 collapse_prey, collapse_body = 유효 길이/2).
## 시뮬 sim44 `refl` 항목 hyper=True와 같은 식.
@export var hyper := false

var ability_on := true:
	set(value):
		ability_on = value
		_tint()

## ItemMark·HUD 클릭 크기(중력원의 body_radius와 같은 자리).
var body_radius := 30.0


func _ready() -> void:
	super._ready()
	add_to_group(ITEM_GROUP)
	if hyper:
		add_to_group(PREY_GROUP)
		var sp := get_node_or_null("Sprite2D") as Sprite2D
		if sp:
			sp.texture = HYPER_TEX
	body_radius = maxf(30.0, eff_length() * 0.3)
	_tint()


## 판정·그림에 쓰는 판 길이(초가속 + 능력 켜짐이면 × REFLECTOR_HYPER_LEN).
func eff_length() -> float:
	return length * (BodyClass.REFLECTOR_HYPER_LEN if hyper and ability_on else 1.0)


## T161b 붕괴 블랙홀이 삼키는 기준(중심 거리 − 이 값 ≤ 지평선). StageBase가 collapse_prey 그룹만 본다.
func collapse_body() -> float:
	return eff_length() * 0.5


func is_ability_object() -> bool:
	return true


func _bounce_out(v: Vector2, ship: Node2D) -> Vector2:
	if not ability_on:
		return super._bounce_out(v, ship)
	var out := v * (BodyClass.REFLECTOR_HYPER if hyper else BodyClass.REFLECTOR_BOOST)
	var vmax: float = ship.max_speed
	if out.length() > vmax:
		out = out.normalized() * vmax
	return out


## 능력 무효면 금색 테두리 그림을 원본 반사판 색으로 내린다(그림만).
func _tint() -> void:
	var sprite := get_node_or_null("Sprite2D") as Sprite2D
	if sprite:
		sprite.modulate = Color(1, 1, 1) if ability_on else Color(0.7, 0.75, 0.85)
		sprite.scale = Vector2(eff_length() / SVG_LENGTH, 1.0)
