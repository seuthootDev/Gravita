extends Node2D

## 달의 그림자(사람 2026-12-17): 테서랙트 방 안은 밖에서 보이지 않지만, 방 안 달이 있으면 주황 블랙홀 둘레에
## 같은 각도·방향·속도로 도는 빛 점(그림자)을 그린다. 방에서 가까운 궤도 = 안쪽 원, 점 크기 = 달 크기.
## 그림만(물리·판정 없음). StageBase._setup_tesseract가 주황 블랙홀마다 붙이고, OrangeHole.close()(본 맵 2)에서 숨긴다.

const C := Color(1.0, 0.66, 0.30)
const R0 := 58.0  # 안쪽 궤도 반경(블랙홀 원반 바로 밖)
const DR := 17.0  # 궤도 사이 간격

var _moons: Array = []  # [[달, 궤도 중심 노드], ...] 궤도 반경 순


static func attach(hole: Node2D, room_rect: Rect2, root: Node) -> void:
	var e = load("res://scenes/objects/space_objects/MoonEcho.gd").new()
	e.name = "MoonEcho"
	e.z_index = 2
	for n in root.find_children("*", "", true, false):
		if n is Node2D and n.get("orbit_target") is NodePath and room_rect.has_point((n as Node2D).global_position):
			var c := n.get_node_or_null(n.get("orbit_target"))
			if c is Node2D:
				e._moons.append([n, c])
	if e._moons.is_empty():
		e.free()
		return
	e._moons.sort_custom(func(a, b) -> bool: return float(a[0].get("orbit_radius")) < float(b[0].get("orbit_radius")))
	hole.add_child(e)


func _process(_d: float) -> void:
	queue_redraw()


func _draw() -> void:
	for i in _moons.size():
		var m: Node2D = _moons[i][0]
		var c: Node2D = _moons[i][1]
		if not is_instance_valid(m) or not is_instance_valid(c):
			continue
		var r := R0 + DR * i
		var n := 56 + 8 * i
		for k in n:
			if k % 2 == 0:
				draw_arc(Vector2.ZERO, r, TAU * k / n, TAU * (k + 1) / n, 3, Color(C, 0.45), 1.3, true)
		var a := (m.global_position - c.global_position).angle()
		var p := Vector2(cos(a), sin(a)) * r
		var br = m.get("body_radius")
		var s := clampf((float(br) if br != null else 14.0) * 0.32, 3.5, 7.5)
		draw_circle(p, s * 2.2, Color(C, 0.22))
		draw_circle(p, s, Color(1.0, 0.88, 0.68, 0.95))
