class_name ObsBackdrop
extends Control

## "현대 천문대" 바탕: 미드나잇 칠 + 32px 좌표 격자 + (선택) 동심원·축 선. 메뉴 화면 맨 뒤에 깐다.

const GRID := 32.0
## 동심원 중심(화면 비율)과 반지름들(px). 비우면 안 그린다.
var rings_center := Vector2(0.7, 0.5)
var rings: PackedFloat32Array = []
var axes := false
var fill := true


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	resized.connect(queue_redraw)


func _draw() -> void:
	if fill:
		draw_rect(Rect2(Vector2.ZERO, size), UiKit.C_BG)
	var x := 0.0
	while x <= size.x:
		draw_line(Vector2(x, 0), Vector2(x, size.y), UiKit.C_GRID, 1.0)
		x += GRID
	var y := 0.0
	while y <= size.y:
		draw_line(Vector2(0, y), Vector2(size.x, y), UiKit.C_GRID, 1.0)
		y += GRID
	var c := size * rings_center
	for r in rings:
		draw_arc(c, r, 0, TAU, 128, Color(1, 1, 1, 0.06), 1.0, true)
	if axes:
		var a := Color(1, 1, 1, 0.09)
		draw_line(Vector2(c.x - size.y * 0.48, c.y), Vector2(c.x + size.y * 0.48, c.y), a, 1.0)
		draw_line(Vector2(c.x, c.y - size.y * 0.46), Vector2(c.x, c.y + size.y * 0.46), a, 1.0)
