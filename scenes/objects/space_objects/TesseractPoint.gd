extends Node2D

## 테서랙트 방 포인트(T126a). TesseractRoom 자식. 닿으면(우주선 중심 거리 < TESS_POINT_R + Reach = Goal과 같은 44)
## 본 맵 2에 element(본 맵 노드, 오렌지 요소)가 생긴다. 판정은 StageBase 기하(프레임 정수, 시뮬 sim32 = 여러 Goal).
## 기호: index 0 = ●, 1 = ▲, 2 = ◆ (본 맵 1 윤곽 TessOutline과 같은 기호).

const C_POINT := Color(1.0, 0.72, 0.38)

@export var index := 0
## 이 포인트가 본 맵 2에 만드는 요소(스테이지 안 노드 경로, 이 노드 기준).
@export var element: NodePath
## 요소가 노드 여럿일 때(T127e: 웜홀 짝 = 끝점 둘 + 연결 점선). element와 함께 쓰면 둘 다 넣는다.
@export var elements: Array[NodePath] = []
## 방에 적는 요소 이름(예: "반사판").
@export var label := ""
## 답 하나가 기믹 둘을 만들 때 둘째 이름(144 밀리초 펄서, 86 위성). 첫 이름 아랫줄에 "+ 이름"(사람 2026-12-31).
@export var label2 := ""
## T161d 초강화 이중 테서랙트: 검은 원 + 붕괴 주황 ACC 고리(TesseractRoom.hyper가 켬, 판정 그대로).
var hyper := false


func is_tesseract_point() -> bool:
	return true


## 이 포인트의 요소 노드 경로 전부(element + elements, 빈 경로 뺌).
func element_paths() -> Array[NodePath]:
	var out: Array[NodePath] = []
	if not element.is_empty():
		out.append(element)
	for e in elements:
		if not e.is_empty():
			out.append(e)
	return out


func hits(pos: Vector2) -> bool:
	return pos.distance_to(global_position) < BodyClass.TESS_POINT_R + BodyClass.SHIP_REACH_RADIUS


static func draw_symbol(ci: CanvasItem, c: Vector2, idx: int, s: float, col: Color) -> void:
	match idx:
		0:
			ci.draw_circle(c, s * 0.8, col)
		1:
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -s), c + Vector2(s * 0.95, s * 0.7), c + Vector2(-s * 0.95, s * 0.7)]), col)
		_:
			ci.draw_colored_polygon(PackedVector2Array([c + Vector2(0, -s), c + Vector2(s * 0.8, 0), c + Vector2(0, s), c + Vector2(-s * 0.8, 0)]), col)


func _draw() -> void:
	var r := BodyClass.TESS_POINT_R
	var cp: Color = BodyClass.COLLAPSE_ACC if hyper else C_POINT
	draw_circle(Vector2.ZERO, r + 14, Color(cp, 0.08))
	draw_circle(Vector2.ZERO, r + 6, Color(cp, 0.12))
	if hyper:
		draw_circle(Vector2.ZERO, r, Color(0, 0, 0, 0.85))
	draw_arc(Vector2.ZERO, r, 0, TAU, 48, Color(cp, 0.9), 3.5 if hyper else 2.5, true)
	draw_symbol(self, Vector2.ZERO, index, 10.0, Color(1, 0.93, 0.82))
	if label != "":
		_draw_name(tr(label), r + 22, Color(cp, 0.85))  # T132d: 91~ 칸은 번역 키(TESS_LBL_*), 옛 칸은 글자 그대로(키가 없으면 tr이 그대로 돌려줌)
		if label2 != "":
			_draw_name("+ " + tr(label2), r + 41, Color(cp, 0.85))


func _draw_name(txt: String, y: float, col: Color) -> void:
	var f := ThemeDB.fallback_font
	var w := f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
	draw_string(f, Vector2(-w * 0.5, y), txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, col)
