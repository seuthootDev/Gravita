@tool
extends "res://scenes/objects/space_objects/GravLens.gd"

## 아인슈타인 링(T151b, 중력 렌즈의 강화판): 원형 영역(radii.x = radii.y, 시작안 110~140) 안에서 우주선 그림이 둘로 보인다
## — ±shift로 벌어진 두 상이 함께 turn_deg만큼 꺾여 날아감(images, 2026-12-24), 가장자리 EDGE 띠에서 진짜 자리로 모임.
## 진짜 표시는 없고 물리·판정은 진짜 자리(두 상의 가운데가 아님). StageBase._update_lens가 images로 두 상을 옮긴다. 시뮬에 없음(보기만).
## 능력 무효 아이템이면 원본 렌즈(상 하나, +shift, 유리 그림).

## 그림(2026-12-24 사람 결정, 금색 띠 → 소용돌이): 원본 유리를 보랏빛으로 + 셰이더 소용돌이(중심일수록 세게, 천천히 돎).
const C_VIOLET := Color(0.74, 0.70, 1.0)
const C_VIOLET_GLASS := Color(0.55, 0.55, 1.0)
const SWIRL := 3.0 ## 소용돌이 비틀림(rad, 중심 기준)
const SPIN_SPEED := 0.6 ## 회전(rad/s, 게임 시간)

## 두 상이 함께 꺾이는 각(도, 2026-12-24 사람 결정: 링마다 +40 또는 −15). 렌즈 무게 w에 비례(가장자리 0).
@export var turn_deg := 40.0

var ability_on := true:
	set(value):
		ability_on = value
		_apply_swirl()
		queue_redraw()
## ItemMark·HUD 클릭 크기.
var body_radius: float:
	get:
		return maxf(radii.x, radii.y)


func _ready() -> void:
	super._ready()
	_apply_swirl()
	if not Engine.is_editor_hint():
		add_to_group("item_target")


func is_ability_object() -> bool:
	return true


## 상이 둘인가.
func doubles() -> bool:
	return ability_on


## 둘째 상의 어긋남(능력 무효면 첫 상과 같음 = 상 하나).
func ghost_shift() -> Vector2:
	return -shift if ability_on else shift


## 이 자리 우주선의 두 상: [첫 상 어긋남, 둘째 상 어긋남, 머리 회전(rad)] (월드).
## 진짜 자리를 링 중심 기준으로 θ = turn_deg·w 돌린 곳 ± (θ 돌린 shift)·w — 두 상이 나란히 θ 방향으로 날아감(가운데 ≠ 진짜).
## 능력 무효 = 원본 렌즈(상 하나 +shift·w, 꺾임 없음).
func images(world_pos: Vector2) -> Array:
	var w := weight(world_pos)
	if not ability_on:
		return [shift * w, shift * w, 0.0]
	var th := deg_to_rad(turn_deg) * w
	var p := global_transform.affine_inverse() * world_pos
	var base := global_transform.basis_xform(p.rotated(th) - p)
	var sh := shift.rotated(th) * w
	return [base + sh, base - sh, th]


func sim_tick(t: float) -> void:
	super.sim_tick(t)
	_apply_swirl()


## 셰이더 소용돌이 값(능력 무효 = 0 → 원본 렌즈).
func _apply_swirl() -> void:
	if _glass == null:
		return
	_glass.material.set_shader_parameter("swirl", SWIRL if ability_on else 0.0)
	_glass.material.set_shader_parameter("spin", _t * SPIN_SPEED if ability_on else 0.0)


func _draw() -> void:
	if not ability_on:
		super._draw()
		return
	_draw_glass(C_VIOLET, C_VIOLET_GLASS)
	# 두 상이 모이는 가장자리 EDGE 띠의 안쪽 선.
	draw_polyline(_ellipse(1.0 - EDGE / body_radius), Color(C_VIOLET, 0.35), 1.5, true)
	var sl := shift.rotated(-global_rotation)
	if preview and _prep:
		_draw_preview(sl, _side_dir(sl))
		_draw_preview(-sl, _side_dir(sl))
