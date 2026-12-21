@tool
extends "res://scenes/objects/space_objects/GeoStorm.gd"

## 자기꼬리 영역(T151b, 강화 설치탄이 설치하는 자기장 영역): 원 radius + tail_dir_deg 쪽 물방울 꼬리, 도는 세기 × MAGTAIL_TURN.
## 행성이 없어 중력·충돌 없음. 꼬리 식 = 자기꼬리 행성(AbilityPlanet.in_tail)과 같음(R = radius). 방향은 steady_spin(±1) 고정.
## 능력 무효(포대가 넘김)면 원본 자기장 영역(원만, × 1). strong은 프리팹에서 true — 캐링턴 효과는 쓰지 않는다(strong_active = false).
## 시뮬 sim42 GEOf 6~8칸.

const C_AURORA := Color(0.35, 1.0, 0.75)

## 꼬리가 뻗는 방향(도, 0 = 오른쪽, 90 = 아래).
@export var tail_dir_deg := 0.0:
	set(value):
		tail_dir_deg = value
		queue_redraw()


func strong_active() -> bool:
	return false


func turn_mult() -> float:
	return BodyClass.MAGTAIL_TURN if ability_on else 1.0


func in_zone(world_pos: Vector2) -> bool:
	if super.in_zone(world_pos):
		return true
	if not ability_on or decor or (_dep != null and not _dep.deploy_on(_f)):
		return false
	var rel := world_pos - global_position
	var d := Vector2.from_angle(deg_to_rad(tail_dir_deg))
	var ls := _axis_len()
	var t := clampf((rel.x * d.x + rel.y * d.y) / ls, 0.0, 1.0)
	return (rel - d * (t * ls)).length() < radius + (BodyClass.MAGTAIL_END - radius) * t


func _axis_len() -> float:
	return radius + BodyClass.MAGTAIL_LEN - BodyClass.MAGTAIL_END


## 꼬리 윤곽(원점 기준, 한쪽 옆선 → 끝 반원 → 다른 옆선). 설치 전 점선(Turret)과 켜진 그림이 같이 쓴다.
func tail_outline() -> PackedVector2Array:
	var d := Vector2.from_angle(deg_to_rad(tail_dir_deg))
	var nrm := Vector2(-d.y, d.x)
	var ls := _axis_len()
	var pts := PackedVector2Array()
	for i in 33:
		var t := float(i) / 32.0
		pts.append(d * (t * ls) + nrm * lerpf(radius, BodyClass.MAGTAIL_END, t))
	for i in range(1, 16):
		pts.append(d * ls + Vector2.from_angle(d.angle() + PI / 2.0 - PI * i / 16.0) * BodyClass.MAGTAIL_END)
	for i in 33:
		var t := 1.0 - float(i) / 32.0
		pts.append(d * (t * ls) - nrm * lerpf(radius, BodyClass.MAGTAIL_END, t))
	return pts


func _draw() -> void:
	super._draw()
	if not ability_on or decor:
		return
	var d := Vector2.from_angle(deg_to_rad(tail_dir_deg))
	var nrm := Vector2(-d.y, d.x)
	var ls := _axis_len()
	var poly := tail_outline()
	var fill := poly.duplicate()
	for i in range(1, 16):  # 원 뒤쪽 반까지 채운다(꼬리 뿌리에서 원이 반으로 갈라져 보이지 않게)
		fill.append(-nrm.rotated(-PI * i / 16.0) * radius)
	draw_colored_polygon(fill, Color(C_AURORA, 0.09))
	draw_polyline(poly, Color(C_AURORA, 0.6), 2.0, true)
	for j in 5:  # 오로라 가닥: 뿌리에서 끝으로 흘러감
		var off := (float(j) / 4.0 - 0.5) * 0.7
		var u0 := fposmod(_t * 0.35 + j * 0.21, 1.0)
		var pts := PackedVector2Array()
		for i in 9:
			var t := clampf(u0 * 0.7 + i * 0.04, 0.0, 1.0)
			pts.append(d * (t * ls) + nrm * (lerpf(radius, BodyClass.MAGTAIL_END, t) * (off + sin(_t * 2.0 + j * 1.7 + i * 0.8) * 0.15)))
		draw_polyline(pts, Color(C_AURORA, 0.6), 2.0, true)
	for i in 24:  # 바깥 끊긴 링 = 강화 표시
		var a0 := i * TAU / 24.0 + float(steady_spin) * _t * 0.3
		draw_arc(Vector2.ZERO, radius + 8.0, a0, a0 + TAU / 48.0, 6, Color(C_AURORA, 0.65), 2.0, true)
