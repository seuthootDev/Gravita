extends Node2D

## 주황 블랙홀(T126a, 테서랙트 입구). 중력·영향권 링 = 블랙홀 등급 반경·굵기, 색은 주황(테서랙트, 사람 2026-12-17).
## 몸체만 주황. KillZone이 없다: 코어 판정은 StageBase가 기하로 한다(core_hits → 방 진입, 실패 아님).
## 본 맵 2(MAIN2)에서 close(): 중력 그룹에서 빠지고 흐린 고리로 남는다.

const GROUP := "orange_hole"
## 테서랙트 중력장 링 색(TessOutline.C와 같은 주황).
const TESS_FIELD := Color(1.0, 0.66, 0.30)

var gravity_strength: float = BodyClass.BLACK_HOLE["strength"]
var gravity_radius: float = BodyClass.BLACK_HOLE["radius"]
var gravity_min_dist: float = BodyClass.BLACK_HOLE["min_dist"]
## ItemMark·HUD 클릭 크기(열려 있는 동안은 아이템을 못 거니 쓰이지 않지만 다른 중력원과 같은 자리).
var body_radius: float = BodyClass.BLACK_HOLE["body"]
var closed := false
## T157 이중 테서랙트: 짝 방(TesseractRoom.room_id). 단일은 0.
@export var room_id := 0
var _dormant := false
var _strong := false
## T161d 초강화 이중 테서랙트: 검은 몸 + 붕괴 주황 칠 · 끌림(_pull_f > 0이면 끌리는 중: 층 frame 0의 자리 _pull_p0 → 블랙홀 중심 _pull_c).
var _hyper := false
var _pull_f := 0
var _pull_p0 := Vector2.ZERO
var _pull_c := Vector2.ZERO


func _ready() -> void:
	add_to_group(Gravity.GROUP)
	add_to_group(GROUP)
	BodyClass.apply_viz(get_node_or_null("GravityViz"), BodyClass.BLACK_HOLE)
	# 테서랙트 중력장 링 = 주황 점선(사람 2026-12-17). 반경·굵기는 블랙홀 등급 그대로, 색만.
	var viz := get_node_or_null("GravityViz")
	if viz:
		var c: Color = BodyClass.BLACK_HOLE["color"]
		viz.set("dash_color", Color(TESS_FIELD, c.a))
		viz.queue_redraw()


func is_orange_hole() -> bool:
	return true


## T145c 강화 테서랙트: 붉은 주황 그림(규칙 그대로). StageBase._setup_tesseract가 TesseractRoom.strong일 때 부른다.
func make_strong() -> void:
	_strong = true
	var sp := get_node_or_null("Sprite2D") as Sprite2D
	if sp:
		sp.texture = preload("res://assets/svg/space/blackhole_redorange.svg")
	var viz := get_node_or_null("GravityViz")
	if viz:
		var c: Color = BodyClass.BLACK_HOLE["color"]
		viz.set("dash_color", Color(TESS_FIELD * BodyClass.TESS_STRONG_TINT, c.a))
		viz.queue_redraw()
	var echo := get_node_or_null("MoonEcho") as CanvasItem
	if echo:
		echo.modulate = BodyClass.TESS_STRONG_TINT


## T161d 초강화 이중 테서랙트 그림(규칙 그대로): 검은 몸 + 기운 정사각 두 겹(테서랙트 입방체) + 붕괴 주황 ACC. 중력 링·흐린 고리 = ACC.
func make_hyper() -> void:
	_hyper = true
	var sp := get_node_or_null("Sprite2D") as Sprite2D
	if sp:
		sp.texture = preload("res://assets/svg/space/blackhole_tess_collapse.svg")
	var viz := get_node_or_null("GravityViz")
	if viz:
		var c: Color = BodyClass.BLACK_HOLE["color"]
		viz.set("dash_color", Color(BodyClass.COLLAPSE_ACC, c.a))
		viz.queue_redraw()
	var echo := get_node_or_null("MoonEcho") as CanvasItem
	if echo:
		echo.modulate = BodyClass.COLLAPSE_ACC


## T161d: 문이 열린 층 frame 0에 부름(StageBase._start_mid). c = 붕괴 블랙홀 중심, seconds = TesseractRoom.pull_seconds.
func start_pull(c: Vector2, seconds: float) -> void:
	_pull_f = maxi(roundi(seconds * 60.0), 1)
	_pull_p0 = global_position
	_pull_c = c


func is_pulled() -> bool:
	return _pull_f > 0 and not closed


## 층 frame f의 자리(StageBase._apply_collapse, 중력 합산 전). 시뮬 sim44 tess['pull'].
func pull_update(f: int) -> void:
	var t := minf(float(f) / float(_pull_f), 1.0)
	global_position = _pull_p0 + (_pull_c - _pull_p0) * (t * t)
	queue_redraw()


## 끌리는 동안만 삼킴 대상(블랙홀 등급 몸체). 아니면 아주 작은 값 = 안 삼킴(흐린 문 B·문 A·옛 칸).
func collapse_body() -> float:
	return body_radius if is_pulled() else -1.0e9


## 코어에 닿았나: 우주선 중심 거리 < 코어 판정 반경(그림 반경 × HITBOX_SCALE). 시뮬 sim32와 같은 식(T126b).
func core_hits(pos: Vector2) -> bool:
	return not closed and pos.distance_to(global_position) < BodyClass.hitbox(body_radius)


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	if closed:
		return Vector2.ZERO
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)


## T157 이중 테서랙트 MAIN1의 방 B 문: 아직 안 열림(가속 0·코어 없음). 중력 그룹에는 남겨 합산 순서를 지킨다(0을 더함).
## 그림 = 흐린 몸체 + 주황 점선 고리(코어 판정 반경).
func make_dormant() -> void:
	closed = true
	_dormant = true
	var viz := get_node_or_null("GravityViz") as CanvasItem
	if viz:
		viz.visible = false
	var sp := get_node_or_null("Sprite2D") as CanvasItem
	if sp:
		sp.modulate = Color(1, 1, 1, 0.35)
	var echo := get_node_or_null("MoonEcho") as CanvasItem
	if echo:
		echo.visible = false
	queue_redraw()


## T157 MAIN2: 방 B 문이 열림(중력·코어·그림 원래대로).
func open() -> void:
	closed = false
	_dormant = false
	var viz := get_node_or_null("GravityViz") as CanvasItem
	if viz:
		viz.visible = true
	var sp := get_node_or_null("Sprite2D") as CanvasItem
	if sp:
		sp.modulate = Color(1, 1, 1, 1)
	var echo := get_node_or_null("MoonEcho") as CanvasItem
	if echo:
		echo.visible = true
	queue_redraw()


func _draw() -> void:
	if is_pulled():  # T161d: 블랙홀 쪽 짧은 주황 점선 꼬리(끌려간다, 그림만)
		var d := _pull_c - global_position
		if d.length() > 1.0:
			var u := d.normalized()
			for i in 4:
				var a := u * (34.0 + 18.0 * i)
				draw_line(a, a + u * 10.0, Color(BodyClass.COLLAPSE_ACC, 0.75 - 0.15 * i), 3.0, true)
	if not _dormant:
		return
	var r := BodyClass.hitbox(body_radius) + 10.0
	var col := TESS_FIELD * BodyClass.TESS_STRONG_TINT if _strong else TESS_FIELD
	if _hyper:
		col = BodyClass.COLLAPSE_ACC
	col.a = 0.8
	var n := 24
	for i in n:
		var a0 := TAU * i / n
		draw_arc(Vector2.ZERO, r, a0, a0 + TAU / n * 0.55, 6, col, 2.0, true)


## 본 맵 2: 닫힘(중력·코어 없음). 그림은 흐린 주황 고리만.
func close() -> void:
	closed = true
	_dormant = false
	queue_redraw()
	remove_from_group(Gravity.GROUP)
	var viz := get_node_or_null("GravityViz") as CanvasItem
	if viz:
		viz.visible = false
	var sp := get_node_or_null("Sprite2D") as CanvasItem
	if sp:
		sp.modulate = Color(1, 1, 1, 0.25)
	var echo := get_node_or_null("MoonEcho") as CanvasItem  # 달의 그림자: 본 맵 2에서는 숨김
	if echo:
		echo.visible = false
