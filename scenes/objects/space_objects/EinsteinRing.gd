@tool
extends "res://scenes/objects/space_objects/GravLens.gd"

## 아인슈타인 링(T151b, 중력 렌즈의 강화판): 원형 영역(radii.x = radii.y, 시작안 110~140) 안에서 우주선 그림이 둘로 보인다
## — +shift와 −shift 자리(가장자리 EDGE 띠에서 둘 다 진짜 자리로 모임). 진짜 표시는 없고 물리·판정은 진짜 자리(두 상의 가운데).
## StageBase._update_lens가 ghost_shift로 둘째 상을 옮긴다(Ship_Player.set_ghost). 시뮬에 없음(보기만).
## 능력 무효 아이템이면 원본 렌즈(상 하나, +shift, 유리 그림).

const C_GOLD := Color(0.78, 0.52, 0.16)
const C_GOLD_HI := Color(1.0, 0.86, 0.5)

var ability_on := true:
	set(value):
		ability_on = value
		queue_redraw()
## ItemMark·HUD 클릭 크기.
var body_radius: float:
	get:
		return maxf(radii.x, radii.y)


func _ready() -> void:
	super._ready()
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


func _draw() -> void:
	if not ability_on:
		super._draw()
		return
	var ring := _ellipse(1.0)
	draw_colored_polygon(ring, Color(C_GOLD, 0.045))
	# 닫힌 어두운 금빛 띠: 판정 경계에서 안쪽 EDGE까지(= 두 상이 모이는 띠).
	var mid := 1.0 - EDGE * 0.5 / body_radius
	draw_polyline(_ellipse(mid), Color(C_GOLD, 0.3), EDGE, true)
	draw_polyline(_ellipse(1.0 - EDGE / body_radius), Color(C_GOLD, 0.75), 1.5, true)
	draw_polyline(ring, Color(C_GOLD, 0.16), 9.0, true)
	draw_polyline(ring, Color(C_GOLD_HI, 0.95), 2.5, true)
	# 띠 위를 서로 반대로 도는 밝은 호 두 쌍(늘어난 두 상처럼).
	for i in 2:
		for s: float in [1.0, -1.0]:
			var a := i * PI + s * _t * 0.35 + (0.0 if s > 0.0 else PI * 0.5)
			_arc(mid, a - 0.32, a + 0.32, 5.0, Color(C_GOLD_HI, 0.6))
	var sl := shift.rotated(-global_rotation)
	if preview and _prep:
		_draw_preview(sl, _side_dir(sl))
		_draw_preview(-sl, _side_dir(sl))
