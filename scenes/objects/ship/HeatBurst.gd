extends Node2D

## 과열 폭발 연출(T30). 결과(HEAT)가 난 뒤 보이기만 하는 것이라 시뮬과 무관하다: Tween이 progress를 0→1로 올린다
## (위치는 바꾸지 않는다). 반투명 원 겹침 + 바깥으로 뻗는 파편 선(필터·텍스처 없음).

const DURATION := 0.8
const SPARKS := 12

var progress := 0.0:
	set(value):
		progress = value
		queue_redraw()


func _ready() -> void:
	z_index = 5
	create_tween().tween_property(self, "progress", 1.0, DURATION)


func _draw() -> void:
	var p := progress
	var fade := 1.0 - p
	var r := 8.0 + 52.0 * sqrt(p)
	draw_circle(Vector2.ZERO, r, Color(1.0, 0.37, 0.23, 0.35 * fade))
	draw_circle(Vector2.ZERO, r * 0.7, Color(1.0, 0.71, 0.28, 0.55 * fade))
	draw_circle(Vector2.ZERO, r * 0.38, Color(1.0, 0.95, 0.8, 0.9 * fade))
	draw_arc(Vector2.ZERO, r * 1.15, 0.0, TAU, 64, Color(1.0, 0.55, 0.3, 0.8 * fade), 2.0, true)
	for i in SPARKS:
		var d := Vector2.RIGHT.rotated(i * TAU / SPARKS + 0.3 * (i % 3))
		var a := d * r * (0.9 + 0.1 * (i % 2))
		var b := d * r * (1.35 + 0.25 * (i % 3))
		draw_line(a, b, Color(1.0, 0.8, 0.4, fade), 2.0, true)
