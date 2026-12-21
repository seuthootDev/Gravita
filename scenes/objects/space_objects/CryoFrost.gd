extends Node2D

## 극저온탄(T151a, Turret FREEZE + strong)이 맞은 자리에 남는 서리 영역. StageBase._add_cryo_frost가 만든다.
## 판정 = 우주선 중심 거리 < CRYO_FROST_R, 맞은 프레임부터 CRYO_FROST_F 동안. 감속은 StageBase._apply_abilities(얼음과 같은 ICE_DRAG, 센 값 하나,
## 화염 열과 겹치면 김 규칙). 시뮬 sim41 cfp·cfu와 같은 식. 그림은 sim_tick(t)으로만 바뀐다.

const GROUP := "cryo_frost"
const C_CRYO := Color(0.1, 0.72, 0.88)
const C_RIM := Color(0.82, 0.97, 1.0)

var _from := 0
var _frame := 0


func start(pos: Vector2, f: int) -> void:
	global_position = pos
	_from = f
	_frame = f
	add_to_group(GROUP)
	add_to_group("sim_mover")
	get_parent().move_child(self, 0)  # 우주선·천체 뒤(바닥)에 그린다
	queue_redraw()


func left(f: int) -> int:
	return clampi(_from + BodyClass.CRYO_FROST_F - f, 0, BodyClass.CRYO_FROST_F)


func in_zone(world_pos: Vector2, f: int) -> bool:
	return left(f) > 0 and world_pos.distance_to(global_position) < BodyClass.CRYO_FROST_R


func sim_tick(t: float) -> void:
	_frame = roundi(t * 60.0)
	var st := get_tree().get_first_node_in_group("stage")
	visible = left(_frame) > 0 and not (st != null and st.get("finale_active") == true)
	queue_redraw()


func _draw() -> void:
	var u := float(left(_frame)) / BodyClass.CRYO_FROST_F
	var r := BodyClass.CRYO_FROST_R
	var grow := minf(1.0, (BodyClass.CRYO_FROST_F * (1.0 - u) + 1.0) / 10.0)  # 처음 10프레임 퍼짐(그림만)
	var fade := minf(1.0, u * 6.0)  # 끝나기 0.5초 전부터 옅어짐
	for i in 4:  # 바닥 서리 원판(안쪽이 진함)
		draw_circle(Vector2.ZERO, r * grow * (1.0 - i * 0.2), Color(C_CRYO, 0.09 * fade))
	for i in 6:  # 눈꽃 가지
		var d := Vector2.from_angle(i * TAU / 6.0 + PI / 6.0)
		var n := Vector2(-d.y, d.x)
		draw_line(d * 12.0, d * r * 0.8 * grow, Color(C_RIM, 0.4 * fade), 1.5, true)
		for k: float in [0.4, 0.6]:
			var p := d * r * k * grow
			draw_line(p, p + (d + n) * 9.0, Color(C_RIM, 0.35 * fade), 1.2, true)
			draw_line(p, p + (d - n) * 9.0, Color(C_RIM, 0.35 * fade), 1.2, true)
	draw_arc(Vector2.ZERO, r, 0.0, TAU, 64, Color(C_CRYO, 0.45 * fade), 1.5, true)  # 판정 테두리
	draw_arc(Vector2.ZERO, r, -PI / 2.0, -PI / 2.0 + TAU * u, 64, Color(C_RIM, 0.9 * fade), 2.5, true)  # 남은 시간
