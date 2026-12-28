class_name HandBox
extends StyleBox

## 손으로 그린 듯한 상자(손글씨 UI, 2026-12-28): 네 모서리 둥글기가 제각각이고 변이 살짝 휜다.
## 모양은 크기만으로 정해진다(흔들리지 않음). 컨트롤이 다시 그려질 때만 그린다.

## 모서리 둥글기(가로, 세로) — 왼쪽 위부터 시계 방향. 작은 상자에서는 크기에 맞춰 줄어든다.
const RADII: Array[Vector2] = [Vector2(18, 28), Vector2(32, 17), Vector2(21, 31), Vector2(28, 19)]
const CORNER_STEPS := 8
const EDGE_STEPS := 6
const BOW := 1.0  # 변이 휘는 정도(px)

var fill := Color(0, 0, 0, 0)
var border := Color(1, 1, 1, 0.4)
var width := 2.0


static func make(p_fill: Color, p_border: Color, p_width := 2.0, pad := 0.0) -> HandBox:
	var s := HandBox.new()
	s.fill = p_fill
	s.border = p_border
	s.width = p_width
	s.set_content_margin_all(pad)
	return s


static func outline(rect: Rect2) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var k := minf(1.0, minf(rect.size.x / 62.0, rect.size.y / 62.0))
	var corners: Array[Vector2] = [rect.position, Vector2(rect.end.x, rect.position.y), rect.end, Vector2(rect.position.x, rect.end.y)]
	var inward: Array[Vector2] = [Vector2(1, 1), Vector2(-1, 1), Vector2(-1, -1), Vector2(1, -1)]
	for c in 4:
		var r: Vector2 = RADII[c] * k
		var o: Vector2 = corners[c] + inward[c] * r
		for i in CORNER_STEPS + 1:
			var a := PI + c * PI * 0.5 + PI * 0.5 * i / CORNER_STEPS
			pts.append(o + Vector2(cos(a) * r.x, sin(a) * r.y))
		# 다음 모서리까지 변: 가운데가 안쪽으로 살짝 휨.
		var n := (c + 1) % 4
		var rn: Vector2 = RADII[n] * k
		var from := pts[pts.size() - 1]
		var na := PI + n * PI * 0.5
		var to: Vector2 = corners[n] + inward[n] * rn + Vector2(cos(na) * rn.x, sin(na) * rn.y)
		var side := Vector2(0, 1).rotated(c * PI * 0.5)
		for i in range(1, EDGE_STEPS):
			var t := float(i) / EDGE_STEPS
			pts.append(from.lerp(to, t) + side * sin(t * PI) * BOW * k * (1.0 if c % 2 == 0 else 0.6))
	return pts


func _draw(to_canvas_item: RID, rect: Rect2) -> void:
	if rect.size.x < 4.0 or rect.size.y < 4.0:
		return
	var pts := outline(rect.grow(-width * 0.5))
	if fill.a > 0.0:
		RenderingServer.canvas_item_add_polygon(to_canvas_item, pts, PackedColorArray([fill]))
	if width > 0.0 and border.a > 0.0:
		pts.append(pts[0])
		RenderingServer.canvas_item_add_polyline(to_canvas_item, pts, PackedColorArray([border]), width, true)
