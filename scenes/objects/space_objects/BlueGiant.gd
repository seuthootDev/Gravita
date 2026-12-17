extends "res://scenes/objects/space_objects/Sun.gd"

## 청색 거성(T136b, 태양의 강화판): 수치 = BodyClass.BLUE_GIANT(몸체·영향권 × GIANT_SCALE, 세기 1,750만),
## 코로나 여유 = CORONA_CALM·FLARE × GIANT_SCALE, 플레어 켜짐 프레임 × GIANT_FLARE(주기 그대로).
## 능력 무효 아이템(is_ability_object)이 걸리면 태양 수치(세기·영향권·코로나 여유·플레어 길이) — 몸체 크기는 그대로.
## 시뮬 sim35 `sun` 항목 strong=True와 같은 식.

const C_G_CORONA := Color(0.62, 0.82, 1.0)
const C_G_EDGE := Color(0.45, 0.62, 1.0)
const C_G_HOT := Color(0.92, 0.97, 1.0)

var ability_on := true:
	set(value):
		ability_on = value
		_apply_strength()


func _init() -> void:
	body_radius = BodyClass.BLUE_GIANT["body"]
	_apply_strength()


func is_ability_object() -> bool:
	return true


func viz_spec() -> Dictionary:
	return BodyClass.BLUE_GIANT if ability_on else BodyClass.SUN


func flare_on_frames() -> int:
	var f := frames_of(flare_on_seconds)
	return roundi(f * BodyClass.GIANT_FLARE) if ability_on else f


func _apply_strength() -> void:
	var spec: Dictionary = BodyClass.BLUE_GIANT if ability_on else BodyClass.SUN
	gravity_strength = spec["strength"]
	gravity_radius = spec["radius"]
	gravity_min_dist = spec["min_dist"]
	var k := BodyClass.GIANT_SCALE if ability_on else 1.0
	corona_calm = BodyClass.CORONA_CALM * k
	corona_flare = BodyClass.CORONA_FLARE * k
	col_corona = C_G_CORONA if ability_on else C_G_CORONA.lerp(Color(0.7, 0.72, 0.8), 0.5)
	col_edge = C_G_EDGE
	col_hot = C_G_HOT
	if is_inside_tree():
		BodyClass.apply_viz(get_node_or_null("GravityViz"), viz_spec())
		_update(_frame)


## 강화 표시: 코로나 경계 바깥 끊긴 링(용암·액체질소와 같은 말투). 능력 무효면 끔.
func _draw_extra(r: float) -> void:
	if not ability_on:
		return
	for i in 24:
		var a0 := i * TAU / 24.0
		draw_arc(Vector2.ZERO, r + 8.0, a0, a0 + TAU / 48.0, 6, Color(col_edge, 0.6), 2.0, true)
