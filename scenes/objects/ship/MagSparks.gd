extends Node2D

## 자기장 영역 안 전기 불꽃(T42, 보이기만). 우주선 자식. 모양은 물리 frame으로만 바뀐다(결정적, 시뮬 무관).
## 선체 둘레에 짧은 지그재그 번개 3개가 자리를 바꿔 가며 번쩍인다.

const C_SPARK := Color(1.0, 0.95, 0.48)
const BOLTS := 3

var frame := 0:
	set(value):
		frame = value
		queue_redraw()


func _draw() -> void:
	var step := frame / 4  # 4프레임마다 모양이 바뀐다
	for i in BOLTS:
		var a := (step * 2.39 + i * TAU / BOLTS)
		var start := Vector2.RIGHT.rotated(a) * 16.0
		var dir := Vector2.RIGHT.rotated(a)
		var side := dir.orthogonal()
		var pts := PackedVector2Array([start])
		for k in 3:
			var zig := 4.0 if (k + step + i) % 2 == 0 else -4.0
			pts.append(start + dir * (5.0 * (k + 1)) + side * zig)
		draw_polyline(pts, Color(C_SPARK, 0.9), 1.5, true)
		draw_polyline(pts, Color(C_SPARK, 0.25), 4.0, true)
