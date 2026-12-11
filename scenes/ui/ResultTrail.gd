extends Control

## 결과 궤적(T107, 모든 스테이지 — 2026-12-11 사람 결정). HUD 결과·실패 패널의 어둡게 깐 막 위·패널 아래에 그린다(보이기 전용).
## 실제 궤적 = 반투명 흰 점선(StageBase.flight_trail, 판정은 이 자리), 추진 구간(flight_burn)은 굵은 주황 점선(T107b). 비행 중에는 그리지 않는다(결과 뒤에만 만든다).
## 렌즈 튜토리얼(stage.lens_result_paths, 56·57)만 보였던 그림의 궤적 = 금색 점선(렌즈 안에서만 실제 궤적과 갈라짐, T97).
## 월드 좌표 → 화면 좌표는 뷰포트 캔버스 변환(우주선 Camera2D·StageCamera 모두, 큰 맵은 물러나는 동안 따라 바뀐다).

const C_REAL := Color(1, 1, 1, 0.55)
const C_SEEN := Color(1.0, 0.84, 0.45, 0.85)
## 추진 구간(T107b, 연료가 탄 프레임): 불꽃 주황(ASSETS `thrust` 그라디언트 가운데 — 렌즈 금색과 구별) + 굵게.
const C_BURN := Color(1.0, 0.48, 0.24, 0.95)
const W_REAL := 2.0
const W_BURN := 3.5
## 점선 길이·틈(화면 px).
const DASH := 7.0
const GAP := 6.0
## 패널 후보 띠 폭(화면 px, 패널 최소 폭 380 + 여유).
const PANEL_BAND := 420.0
## 한 물리 프레임에 이보다 멀리 옮겨지면(웜홀 순간이동) 선을 끊는다(월드 px, 최고 속도 ≈ 10px/프레임).
const JUMP := 40.0

var stage: Node
## 결과 패널(보이는 동안 이 상자 안에는 궤적을 그리지 않는다 — 반투명 패널 위로 선이 비치지 않게).
var mask: Control


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func _lens_paths() -> bool:
	return bool(stage.get("lens_result_paths")) and not stage._lenses.is_empty()


## 결과 화면의 캔버스 변환: 큰 맵은 StageCamera가 물러난 뒤의 전체 보기, 작은 맵은 지금 변환.
func _final_xform() -> Transform2D:
	var cam := stage.get_node_or_null(StageCamera.NAME) as StageCamera
	return cam.result_canvas_xform() if cam else get_viewport().get_canvas_transform()


## 결과 패널을 둘 쪽: −1 왼쪽 40% · 0 가운데 · +1 오른쪽 40%.
## 렌즈 튜토리얼은 렌즈(궤적이 갈라지는 곳) 반대쪽(T97 그대로). 그 밖은 궤적 끝을 덮지 않는 쪽 중 패널 폭 띠 안 궤적 화면 길이가 가장 짧은 쪽(같으면 가운데).
func panel_side() -> int:
	var w := get_viewport().get_visible_rect().size.x
	var xf := _final_xform()
	if _lens_paths():
		var sx := 0.0
		for l in stage._lenses:
			sx += (xf * (l.global_position as Vector2)).x
		sx /= maxf(1.0, stage._lenses.size())
		return 1 if sx < w * 0.5 else -1
	var centers := {0: w * 0.5, -1: w * 0.2, 1: w * 0.8}
	var counts := {0: 0.0, -1: 0.0, 1: 0.0}  # 띠 안 궤적의 화면 길이(느린 구간이 점 수로 부풀지 않게)
	var trail: PackedVector2Array = stage.flight_trail
	for i in trail.size() - 1:
		var a: Vector2 = xf * trail[i]
		var b: Vector2 = xf * trail[i + 1]
		if trail[i].distance_to(trail[i + 1]) > JUMP:
			continue
		var mx := (a.x + b.x) * 0.5
		for side in centers:
			if absf(mx - float(centers[side])) < PANEL_BAND * 0.5:
				counts[side] += a.distance_to(b)
	# 궤적 끝(Goal·충돌·맵 밖 자리)을 덮는 쪽은 고르지 않는다 — 어디서 끝났는지가 가장 중요하다.
	var end_x: float = (xf * trail[trail.size() - 1]).x if trail.size() > 0 else -1e9
	var best: int = 99
	for side: int in [0, -1, 1]:
		if absf(end_x - float(centers[side])) < PANEL_BAND * 0.5:
			continue
		if best == 99 or counts[side] < counts[best]:
			best = side
	if best == 99:
		best = 0
	return best


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	if stage == null:
		return
	var trail: PackedVector2Array = stage.flight_trail
	if trail.size() < 2:
		return
	var xf := get_viewport().get_canvas_transform()
	var box := Rect2()
	if mask != null and is_instance_valid(mask) and mask.is_visible_in_tree():
		box = Rect2(mask.global_position - global_position, mask.size).grow(6.0)
	var real := PackedVector2Array()
	for p in trail:
		real.append(xf * p)
	if _lens_paths():
		var seen := PackedVector2Array()
		for p in trail:
			var off := Vector2.ZERO
			for l in stage._lenses:
				off += l.offset_at(p)
			seen.append(xf * (p + off))
		for i in range(0, seen.size() - 1, 2):
			if (seen[i] != real[i] or seen[i + 1] != real[i + 1]) and not box.has_point(seen[i]) and not box.has_point(seen[i + 1]):
				draw_line(seen[i], seen[i + 1], C_SEEN, 2.0, true)
	_dotted(real, trail, stage.flight_burn, box)
	var last := real[real.size() - 1]
	if not box.has_point(last):
		draw_circle(last, 4.0, C_REAL)


## 화면 길이 기준 점선(속도와 상관없이 같은 간격). 패널 상자 안·순간이동 구간은 건너뛴다.
## 마디 i→i+1은 점 i+1의 프레임에 움직인 길이라 burn[i + 1]로 색을 고른다(점선 위상은 색이 바뀌어도 이어진다).
func _dotted(pts: PackedVector2Array, world: PackedVector2Array, burn: PackedByteArray, box: Rect2) -> void:
	var phase := 0.0  # 지금 마디 안에서 간 거리(0 ~ DASH + GAP)
	for i in pts.size() - 1:
		if world[i].distance_to(world[i + 1]) > JUMP:
			phase = 0.0
			continue
		var a := pts[i]
		var b := pts[i + 1]
		var seg := a.distance_to(b)
		var hot := i + 1 < burn.size() and burn[i + 1] == 1
		var col := C_BURN if hot else C_REAL
		var wid := W_BURN if hot else W_REAL
		var s := 0.0
		while s < seg:
			var on := phase < DASH
			var step := minf((DASH - phase) if on else (DASH + GAP - phase), seg - s)
			if on:
				var p0 := a.lerp(b, s / seg)
				var p1 := a.lerp(b, (s + step) / seg)
				if not box.has_point(p0) and not box.has_point(p1):
					draw_line(p0, p1, col, wid, true)
			s += step
			phase = fmod(phase + step, DASH + GAP)
