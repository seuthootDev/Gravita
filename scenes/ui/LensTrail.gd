extends Control

## 중력 렌즈 결과 궤적(T97). HUD 결과·실패 패널의 어둡게 깐 막 위·패널 아래에 그린다(보이기 전용).
## 실제 궤적 = 흰 실선(판정은 이 자리), 보였던 그림의 궤적 = 금색 점선(렌즈 안에서만 실선과 갈라짐).
## 월드 좌표 → 화면 좌표는 뷰포트 캔버스 변환(우주선 Camera2D·StageCamera 모두).

const C_REAL := Color(1, 1, 1, 0.9)
const C_SEEN := Color(1.0, 0.84, 0.45, 0.85)

var stage: Node
## 결과 패널(이 상자 안에는 궤적을 그리지 않는다 — 반투명 패널 위로 선이 비치지 않게).
var mask: Control


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


## 결과 패널을 둘 쪽: 렌즈들(화면 좌표) 평균이 화면 왼쪽 반이면 +1(오른쪽), 아니면 −1(왼쪽).
func panel_side() -> int:
	var xf := get_viewport().get_canvas_transform()
	var sx := 0.0
	for l in stage._lenses:
		sx += (xf * l.global_position).x
	sx /= maxf(1.0, stage._lenses.size())
	return 1 if sx < get_viewport().get_visible_rect().size.x * 0.5 else -1


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	if stage == null:
		return
	var trail: PackedVector2Array = stage.lens_trail
	if trail.size() < 2:
		return
	var xf := get_viewport().get_canvas_transform()
	var real := PackedVector2Array()
	var seen := PackedVector2Array()
	for p in trail:
		var off := Vector2.ZERO
		for l in stage._lenses:
			off += l.offset_at(p)
		real.append(xf * p)
		seen.append(xf * (p + off))
	var box := Rect2()
	if mask != null and is_instance_valid(mask):
		box = Rect2(mask.global_position - global_position, mask.size).grow(6.0)
	for i in range(0, seen.size() - 1, 2):
		if (seen[i] != real[i] or seen[i + 1] != real[i + 1]) and not box.has_point(seen[i]) and not box.has_point(seen[i + 1]):
			draw_line(seen[i], seen[i + 1], C_SEEN, 2.0, true)
	# 실제 궤적: 패널 상자 밖 구간만 이어 그린다.
	var run := PackedVector2Array()
	for p in real:
		if box.has_point(p):
			_flush(run)
			run = PackedVector2Array()
		else:
			run.append(p)
	_flush(run)
	var last := real[real.size() - 1]
	if not box.has_point(last):
		draw_circle(last, 4.0, C_REAL)


func _flush(run: PackedVector2Array) -> void:
	if run.size() < 2:
		return
	draw_polyline(run, Color(0, 0, 0, 0.5), 5.0, true)
	draw_polyline(run, C_REAL, 2.5, true)
