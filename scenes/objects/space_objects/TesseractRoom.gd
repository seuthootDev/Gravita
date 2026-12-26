extends Node2D

## 테서랙트 방(T126a). 스테이지 직속 자식으로 두면 StageBase가 테서랙트 스테이지로 돈다(본 맵 1 → 방 → 본 맵 2).
## 방은 본 맵 world_bounds 바깥 먼 좌표(예: 오른쪽 +4000)에 둔다 — 본 맵 천체 영향권이 닿지 않아 중력 합산을 고칠 것이 없다.
## 자식: TesseractPoint 셋(포인트 = 본 맵 2에 생길 오렌지 요소), 방 안 천체(기존 프리팹, 방 자식).
## 그림: 빛 줄 격자(코드, SVG filter 없음). 물리 없음.

const GROUP := "tesseract_room"
const C_LINE := Color(1.0, 0.66, 0.30, 0.10)
const C_STRING := Color(1.0, 0.78, 0.48, 0.30)
const C_FRAME := Color(1.0, 0.66, 0.30, 0.55)
const CELL := 72.0

## 방 크기(방 노드 기준 로컬 사각형 (0,0)~room_size). 한 화면(1152×648)이 기본.
@export var room_size := Vector2(1152, 648)
## 방 진입 자리(로컬)·속도. 블랙홀에 들어간 자리·속도와 무관하게 늘 같다(스펙 2절).
@export var entry_pos := Vector2(120, 324)
@export var entry_vel := Vector2(160, 0)
## T145c 강화 테서랙트: 붉은 주황 칠(블랙홀·윤곽·방·포인트·오렌지 요소). 규칙·판정은 원본 그대로.
@export var strong := false
## T157 이중 테서랙트: 방 번호(0 = 방 A, 1 = 방 B). 짝 주황 블랙홀의 room_id와 같게. 단일은 0.
@export var room_id := 0
## T161d 초강화 이중 테서랙트(150): 검은 몸 + 붕괴 주황 칠(문·방·포인트·요소 베일), 그리고 이 방 문(room_id 1 = 문 B)이
## 문이 열린 층(본 맵 2) frame 0부터 붕괴 블랙홀 쪽으로 끌려가 지평선에 닿으면 삼켜진다(OrangeHole.start_pull). 붕괴 블랙홀이 없으면 칠만.
@export var hyper := false
## 끌려가는 시간(초): s = min(f / pull_f, 1)², 문 자리 = p0 + (블랙홀 중심 − p0)·s.
@export var pull_seconds: float = BodyClass.TESS_HYPER_PULL_S


func _ready() -> void:
	add_to_group(GROUP)
	z_index = -2
	if hyper:
		for p in points():
			p.set("hyper", true)
	elif strong:
		self_modulate = BodyClass.TESS_STRONG_TINT
		for p in points():
			(p as CanvasItem).self_modulate = BodyClass.TESS_STRONG_TINT


func is_tesseract_room() -> bool:
	return true


## 전역 사각형(맵 밖 판정·카메라).
func rect() -> Rect2:
	return Rect2(global_position, room_size)


func points() -> Array:
	var out := []
	for c in get_children():
		if c.has_method("is_tesseract_point"):
			out.append(c)
	out.sort_custom(func(a, b): return a.index < b.index)
	return out


func _draw() -> void:
	var r := Rect2(Vector2.ZERO, room_size)
	var c_line := C_LINE
	var c_string := C_STRING
	var c_frame := C_FRAME
	var c_mark := Color(1.0, 0.7, 0.35, 0.6)
	if hyper:  # T161d: 검은 바탕 + 붕괴 주황 ACC
		var acc := BodyClass.COLLAPSE_ACC
		c_line = Color(acc, 0.12)
		c_string = Color(acc, 0.34)
		c_frame = Color(acc, 0.8)
		c_mark = Color(acc, 0.75)
	draw_rect(r, Color(0.0, 0.0, 0.0, 0.8) if hyper else Color(0.06, 0.03, 0.02, 0.55), true)
	var x := CELL
	while x < room_size.x:
		draw_line(Vector2(x, 0), Vector2(x, room_size.y), c_line, 1.0)
		x += CELL
	var y := CELL
	while y < room_size.y:
		draw_line(Vector2(0, y), Vector2(room_size.x, y), c_line, 1.0)
		y += CELL
	# 빛 줄(굵은 줄 몇 개) — 격자 4칸마다.
	x = CELL * 4
	while x < room_size.x:
		draw_line(Vector2(x, 0), Vector2(x, room_size.y), c_string, 2.0)
		x += CELL * 4
	y = CELL * 3
	while y < room_size.y:
		draw_line(Vector2(0, y), Vector2(room_size.x, y), c_string, 2.0)
		y += CELL * 3
	draw_rect(r.grow(-2), c_frame, false, 3.0)
	# 진입 표시: 들어오는 자리 작은 주황 고리 + 진행 방향 화살촉.
	var d := entry_vel.normalized() if entry_vel.length_squared() > 0.0 else Vector2.RIGHT
	draw_arc(entry_pos, 14, 0, TAU, 32, c_mark, 2.0, true)
	var tip := entry_pos + d * 30
	draw_colored_polygon(PackedVector2Array([tip, tip - d * 10 + d.orthogonal() * 6, tip - d * 10 - d.orthogonal() * 6]), c_mark)
