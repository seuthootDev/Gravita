class_name BrushBar
extends Control

## 붓으로 그은 듯한 막대(연료·열기, 2026-12-28 손글씨 UI). value 0~1. 값이나 색이 바뀔 때만 다시 그린다.

const STEPS := 28
const THICK := 6.0

var value := 1.0:
	set(v):
		v = clampf(v, 0.0, 1.0)
		# 화면에서 0.25px도 안 되는 변화는 그리지 않는다.
		if absf(v - value) * maxf(size.x, 1.0) >= 0.25 or (v != value and (v == 0.0 or v == 1.0)):
			value = v
			queue_redraw()
var color := Color.WHITE:
	set(c):
		if c != color:
			color = c
			queue_redraw()


func _init(w := 180.0) -> void:
	custom_minimum_size = Vector2(w, 14)
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	mouse_filter = Control.MOUSE_FILTER_IGNORE


func _point(t: float) -> Vector2:
	return Vector2(THICK * 0.5 + t * (size.x - THICK), size.y * 0.5 - sin(t * TAU * 0.9) * 2.2 + sin(t * 9.0) * 0.6)


func _stroke(to: float, c: Color) -> void:
	var pts := PackedVector2Array()
	var n := maxi(2, ceili(STEPS * to))
	for i in n + 1:
		pts.append(_point(to * i / n))
	draw_polyline(pts, c, THICK, true)
	draw_circle(pts[0], THICK * 0.5, c, true, -1.0, true)
	draw_circle(pts[n], THICK * 0.5, c, true, -1.0, true)


func _draw() -> void:
	_stroke(1.0, Color(0.20, 0.20, 0.27))
	if value > 0.0:
		_stroke(value, color)
