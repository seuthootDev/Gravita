class_name StageCamera
extends Camera2D

## 큰 맵 카메라(T48). StageBase가 world_bounds가 화면보다 클 때만 만든다(작은 맵은 우주선 Camera2D 그대로).
## 준비 단계: 전체 보기로 시작, 휠 확대·축소(전체 보기 배율 ~ 1.0), 드래그·방향키 이동, F 전체 보기.
## 출발: FOLLOW_BLEND_FRAMES 동안 배율 1.0 + 우주선 중심으로 옮겨 가고, 그 뒤 우주선을 따라간다.
## 결과·실패(T107): RESULT_BLEND_FRAMES 동안 전체 보기로 물러나 결과 궤적 전체가 보이고, 그 뒤 준비 단계 둘러보기 입력이 다시 켜진다.
## 붕괴 피날레(INBOX 2026-12-28 01:20 ②): 붕괴 블랙홀이 있으면 우주선과 지평선을 함께 담도록 물러난다(_follow_finale).
## 보이는 것만 바꾼다(시뮬·판정·리플레이 무관). 위치는 _physics_process와 입력 처리에서만 바꾼다.

const NAME := "StageCamera"
const ZOOM_STEP := 1.15
## 방향키 이동 속도(화면 px/초, 배율로 나눠 세계 px로).
const PAN_SPEED := 900.0
## 출발 뒤 우주선으로 옮겨 가는 시간(물리 프레임, 0.5초).
const FOLLOW_BLEND_FRAMES := 30
## 옮겨 간 뒤 따라가기 부드러움(1/초).
const FOLLOW_RATE := 8.0
## 결과 뒤 전체 보기로 물러나는 시간(물리 프레임, 0.5초).
const RESULT_BLEND_FRAMES := 30
## 붕괴 블랙홀 피날레 카메라(INBOX 2026-12-28 01:20 ②): 우주선 둘레·지평선 바깥 여백(세계 px)과 옮겨 가는 빠르기(1/초).
const FIN_SHIP_PAD := 220.0
const FIN_HOLE_PAD := 80.0
const FIN_RATE := 1.5
const COLLAPSE_GROUP := "collapse"  # CollapseHole.GROUP

var stage: Node2D
var bounds := Rect2()
var fit_zoom := 1.0
## 출발 뒤 지난 물리 프레임(-1 = 준비 단계).
var _follow_f := -1
var _from_zoom := 1.0
var _from_pos := Vector2.ZERO
## 결과 뒤 지난 물리 프레임(-1 = 결과 전).
var _result_f := -1
var _edge: Node2D = null


func setup(s: Node2D) -> void:
	stage = s
	bounds = s.world_bounds
	name = NAME
	var vp := view_size()
	fit_zoom = minf(1.0, minf(vp.x / bounds.size.x, vp.y / bounds.size.y))


func _ready() -> void:
	anchor_mode = Camera2D.ANCHOR_MODE_DRAG_CENTER
	position_smoothing_enabled = false
	make_current()
	fit_view()
	if stage.has_signal("stage_launched"):
		stage.stage_launched.connect(_on_launched)
	if stage.has_signal("stage_cleared"):
		stage.stage_cleared.connect(func(_s, _f): _on_result())
		stage.stage_failed.connect(func(_r): _on_result())
	# 전체 보기에서 맵 가장자리(= 맵 밖 판정 근처)가 보이도록 흐린 테두리를 세계에 그린다.
	var edge := MapEdge.new()
	_edge = edge
	edge.rect = bounds
	edge.cam = self
	stage.add_child.call_deferred(edge)


## T126a 테서랙트 층 전환: 범위를 바꾼다. prep = 본 맵 2 준비 단계(전체 보기 + 둘러보기), 아니면(방) 따라가기 그대로 범위 안 중심으로.
func set_bounds(r: Rect2, prep: bool) -> void:
	bounds = r
	var vp := view_size()
	fit_zoom = minf(1.0, minf(vp.x / bounds.size.x, vp.y / bounds.size.y))
	if _edge:
		_edge.visible = prep
	if prep:
		_follow_f = -1
		fit_view()
	else:
		_follow_f = FOLLOW_BLEND_FRAMES
		zoom = Vector2.ONE
		position = clamp_center(stage.get("ship").global_position, 1.0)


func view_size() -> Vector2:
	return get_viewport_rect().size if is_inside_tree() else Vector2(
		ProjectSettings.get_setting("display/window/size/viewport_width", 1152),
		ProjectSettings.get_setting("display/window/size/viewport_height", 648))


func fit_view() -> void:
	set_view(fit_zoom, bounds.get_center())


## 배율과 중심을 정한다. 배율은 [fit_zoom, 1.0], 중심은 보이는 사각형이 맵 밖으로 나가지 않게 묶는다.
func set_view(z: float, center: Vector2) -> void:
	z = clampf(z, fit_zoom, 1.0)
	zoom = Vector2(z, z)
	position = clamp_center(center, z)


func clamp_center(center: Vector2, z: float) -> Vector2:
	var half := view_size() / (2.0 * z)
	var out := center
	for ax in 2:
		var lo: float = bounds.position[ax] + half[ax]
		var hi: float = bounds.end[ax] - half[ax]
		out[ax] = (bounds.position[ax] + bounds.end[ax]) * 0.5 if lo >= hi else clampf(center[ax], lo, hi)
	return out


## 지금 보이는 세계 사각형(테스트·화살표용).
func visible_rect() -> Rect2:
	var s := view_size() / zoom.x
	return Rect2(position - s * 0.5, s)


func _can_look() -> bool:
	if GameState.replay_mode:
		return false
	if _result_f >= 0:
		return _result_f >= RESULT_BLEND_FRAMES
	return _follow_f < 0 and not stage.get("finished")


## 결과 패널이 볼 화면 변환(물러난 뒤의 전체 보기). 패널 자리를 궤적이 적은 쪽으로 고를 때 쓴다.
func result_canvas_xform() -> Transform2D:
	var c := clamp_center(bounds.get_center(), fit_zoom)
	return Transform2D(Vector2(fit_zoom, 0), Vector2(0, fit_zoom), view_size() * 0.5 - c * fit_zoom)


func _unhandled_input(event: InputEvent) -> void:
	if not _can_look():
		return
	var mb := event as InputEventMouseButton
	if mb and mb.pressed and (mb.button_index == MOUSE_BUTTON_WHEEL_UP or mb.button_index == MOUSE_BUTTON_WHEEL_DOWN):
		var z := zoom.x * (ZOOM_STEP if mb.button_index == MOUSE_BUTTON_WHEEL_UP else 1.0 / ZOOM_STEP)
		z = clampf(z, fit_zoom, 1.0)
		# 마우스 아래 세계 점을 고정한다: world = center + (screen - vp/2) / zoom.
		var off := mb.position - view_size() * 0.5
		var world := position + off / zoom.x
		set_view(z, world - off / z)
		get_viewport().set_input_as_handled()
		return
	var mm := event as InputEventMouseMotion
	if mm and mm.button_mask != 0:
		set_view(zoom.x, position - mm.relative / zoom.x)
		return
	var k := event as InputEventKey
	if k and k.pressed and not k.echo and k.keycode == KEY_F:
		fit_view()
		get_viewport().set_input_as_handled()


func _physics_process(delta: float) -> void:
	if _result_f >= 0 and _result_f < RESULT_BLEND_FRAMES:
		_result_f += 1
		var t := smoothstep(0.0, 1.0, float(_result_f) / RESULT_BLEND_FRAMES)
		var z := lerpf(_from_zoom, fit_zoom, t)
		zoom = Vector2(z, z)
		position = clamp_center(_from_pos.lerp(bounds.get_center(), t), z)
		return
	if _follow_f < 0:
		if not _can_look():
			return
		var dir := Vector2(
			float(Input.is_key_pressed(KEY_RIGHT)) - float(Input.is_key_pressed(KEY_LEFT)),
			float(Input.is_key_pressed(KEY_DOWN)) - float(Input.is_key_pressed(KEY_UP)))
		if dir != Vector2.ZERO:
			set_view(zoom.x, position + dir * PAN_SPEED * delta / zoom.x)
		return
	var ship: Node2D = stage.get("ship")
	if _follow_f >= FOLLOW_BLEND_FRAMES and stage.get("finale_active"):
		var hole := get_tree().get_first_node_in_group(COLLAPSE_GROUP) as Node2D
		if hole:
			_follow_finale(ship.global_position, hole, delta)
			return
	var target := clamp_center(ship.global_position, 1.0)
	if _follow_f < FOLLOW_BLEND_FRAMES:
		_follow_f += 1
		var t := smoothstep(0.0, 1.0, float(_follow_f) / FOLLOW_BLEND_FRAMES)
		var z := lerpf(_from_zoom, 1.0, t)
		zoom = Vector2(z, z)
		position = clamp_center(_from_pos.lerp(target, t), z)
	else:
		position = position.lerp(target, 1.0 - exp(-FOLLOW_RATE * delta))


## 피날레 동안 우주선과 커지는 붕괴 블랙홀(지평선 = 보이는 몸체)을 한 화면에 담는다(보이기만).
func _follow_finale(ship_pos: Vector2, hole: Node2D, delta: float) -> void:
	var r := Rect2(ship_pos - Vector2.ONE * FIN_SHIP_PAD, Vector2.ONE * FIN_SHIP_PAD * 2.0)
	var hr: float = float(hole.get("horizon")) + FIN_HOLE_PAD
	r = r.merge(Rect2(hole.global_position - Vector2.ONE * hr, Vector2.ONE * hr * 2.0))
	r = r.intersection(bounds)
	var vp := view_size()
	var zt := clampf(minf(vp.x / r.size.x, vp.y / r.size.y), fit_zoom, 1.0)
	var w := 1.0 - exp(-FIN_RATE * delta)
	var z := lerpf(zoom.x, zt, w)
	zoom = Vector2(z, z)
	position = clamp_center(position.lerp(r.get_center(), w), z)


## 결과(별자리 카드는 HUD가 연출 뒤에 부른다): 전체 보기로 물러나고 둘러보기를 켠다.
func _on_result() -> void:
	_follow_f = -1
	_result_f = 0
	_from_zoom = zoom.x
	_from_pos = position


func _on_launched() -> void:
	_follow_f = 0
	_from_zoom = zoom.x
	_from_pos = position


## 맵 가장자리 흐린 테두리(세계 좌표, 배율이 바뀌어도 화면에서 같은 굵기).
class MapEdge extends Node2D:
	var rect := Rect2()
	var cam: Camera2D
	var _z := 0.0

	func _ready() -> void:
		name = "MapEdge"
		z_index = -10

	func _process(_delta: float) -> void:
		# 위치는 바꾸지 않는다. 배율이 바뀌면 다시 그린다.
		if cam and not is_equal_approx(cam.zoom.x, _z):
			_z = cam.zoom.x
			queue_redraw()

	func _draw() -> void:
		if _z <= 0.0:
			return
		draw_rect(rect, Color(UiKit.C_HULL, 0.22), false, 2.0 / _z)
