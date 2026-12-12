extends Node2D

## 본 맵 1·방 동안 오렌지 요소 후보 자리(T126a): 주황 점선 윤곽 + 포인트 기호. StageBase가 요소 자리에 만들고 본 맵 2에서 지운다.
## 모양 = 요소 종류: 띠(size) = 돌린 사각형, 반사판(length) = 선분, 그 밖(body_radius) = 원. 그림만.

const C := Color(1.0, 0.66, 0.30, 0.8)

var index := 0
var shape := 0  # 0 원, 1 사각형, 2 선분
var radius := 40.0
var size := Vector2.ZERO
var seg := 0.0


static func for_element(el: Node2D, idx: int) -> Node2D:
	var o = load("res://scenes/objects/space_objects/TessOutline.gd").new()
	o.index = idx
	o.global_position = el.global_position
	o.rotation = el.global_rotation
	o.z_index = 3
	if el.get("size") is Vector2:
		o.shape = 1
		o.size = el.get("size")
	elif el.get("length") != null:
		o.shape = 2
		o.seg = float(el.get("length"))
	else:
		var r = el.get("body_radius")
		o.radius = float(r) if r != null else 40.0
	return o


func _dash_poly(pts: PackedVector2Array) -> void:
	for i in pts.size() - 1:
		var a := pts[i]
		var b := pts[i + 1]
		var n := int(a.distance_to(b) / 14.0)
		for k in n:
			if k % 2 == 0:
				draw_line(a.lerp(b, float(k) / n), a.lerp(b, float(k + 1) / n), C, 2.0, true)


func _draw() -> void:
	match shape:
		1:
			var h := size * 0.5
			_dash_poly(PackedVector2Array([Vector2(-h.x, -h.y), Vector2(h.x, -h.y), Vector2(h.x, h.y), Vector2(-h.x, h.y), Vector2(-h.x, -h.y)]))
		2:
			_dash_poly(PackedVector2Array([Vector2(-seg * 0.5, 0), Vector2(seg * 0.5, 0)]))
			for e in [-seg * 0.5, seg * 0.5]:
				draw_line(Vector2(e, -6), Vector2(e, 6), C, 2.0)
		_:
			var n := maxi(12, int(TAU * radius / 14.0) / 2 * 2)
			for k in n:
				if k % 2 == 0:
					draw_arc(Vector2.ZERO, radius + 6, TAU * k / n, TAU * (k + 1) / n, 4, C, 2.0, true)
	# 기호는 돌리지 않고 윤곽 위쪽에 둔다.
	draw_set_transform(Vector2.ZERO, -rotation)
	var top := -(radius + 22.0) if shape == 0 else -22.0
	draw_circle(Vector2(0, top), 13, Color(0.08, 0.04, 0.02, 0.85))
	draw_arc(Vector2(0, top), 13, 0, TAU, 32, C, 1.5, true)
	preload("res://scenes/objects/space_objects/TesseractPoint.gd").draw_symbol(self, Vector2(0, top), index, 7.0, Color(1, 0.88, 0.7))
