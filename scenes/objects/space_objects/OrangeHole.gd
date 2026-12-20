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


## 코어에 닿았나: 우주선 중심 거리 < 코어 판정 반경(그림 반경 × HITBOX_SCALE). 시뮬 sim32와 같은 식(T126b).
func core_hits(pos: Vector2) -> bool:
	return not closed and pos.distance_to(global_position) < BodyClass.hitbox(body_radius)


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	if closed:
		return Vector2.ZERO
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)


## 본 맵 2: 닫힘(중력·코어 없음). 그림은 흐린 주황 고리만.
func close() -> void:
	closed = true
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
