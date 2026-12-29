extends Node2D

## 펄서(T23): 중력이 주기적으로 켜졌다 꺼진다. gravity_source + sim_mover.
## 켜짐 판단은 프레임 정수로 한다: (frame + phase) % (on + off) < on. export는 초, 60을 곱해 반올림한다.
## 세기·영향권·코어 반경은 BodyClass.PULSAR 한 줄(스테이지에서 덮어쓰지 않는다). 코어 충돌은 늘 켜져 있다.
## 영향권 링은 스스로 그린다: 켜짐 = 밝게 맥동, 꺼짐 = 흐린 점선. 모든 연출은 sim_tick(t)으로만.

## 남은 때 고리: 반지름·굵기.
const COUNT_R := 48.0
const COUNT_W := 6.0

@export var on_seconds := 2.0
@export var off_seconds := 2.0
## 시작 위상(초). frame 0이 주기의 어디인지.
@export var phase_seconds := 0.0

var gravity_strength: float = BodyClass.PULSAR["strength"]
var gravity_radius: float = BodyClass.PULSAR["radius"]
var gravity_min_dist: float = BodyClass.PULSAR["min_dist"]
## 그림 코어 반경. HUD 아이템 링·클릭 판정(ItemMark)이 읽는다(T29).
var body_radius: float = BodyClass.PULSAR["body"]
var is_on := true
## 중력 제거 아이템이 걸렸으면(ItemMark가 넣음) 영향권 링을 늘 꺼짐 모양으로 그린다. 보이기 전용(T29).
var item_off := false:
	set(v):
		item_off = v
		queue_redraw()
var _pulse := 0.0
var _k := 0  # 주기 안 프레임(0 = 켜지는 순간)
@onready var _sprite: Sprite2D = get_node_or_null("Sprite2D")


func _ready() -> void:
	add_to_group(Gravity.GROUP)
	add_to_group("sim_mover")
	var col := get_node_or_null("KillZone/CollisionShape2D") as CollisionShape2D
	if col:
		var circle := CircleShape2D.new()
		circle.radius = BodyClass.hitbox(BodyClass.PULSAR["body"])
		col.shape = circle
	_update(0)


static func frames_of(seconds: float) -> int:
	return int(round(seconds * 60.0))


## 켜짐·꺼짐 길이(프레임). 밀리초 펄서(PulsarMs, T136b)가 덮어쓴다.
func on_frames() -> int:
	return frames_of(on_seconds)


func off_frames() -> int:
	return frames_of(off_seconds)


## frame에서 켜져 있는가(시뮬 tools/stage_sim/sim11.py와 같은 식).
func on_at(frame: int) -> bool:
	var on_f := on_frames()
	var period := on_f + off_frames()
	if period <= 0:
		return true
	return posmod(frame + frames_of(phase_seconds), period) < on_f


func sim_tick(t: float) -> void:
	_update(int(round(t * 60.0)))


func _update(frame: int) -> void:
	is_on = on_at(frame)
	var k := posmod(frame + frames_of(phase_seconds), maxi(1, on_frames() + off_frames()))
	_k = k
	_pulse = 0.5 + 0.5 * sin(k * 0.21) if is_on else 0.0
	if _sprite:
		_sprite.rotation = frame * 0.05
		_sprite.modulate = Color(1, 1, 1, 1.0 if is_on else 0.55)
	queue_redraw()


func get_gravity_accel(world_pos: Vector2) -> Vector2:
	if not is_on:
		return Vector2.ZERO
	return Gravity.accel(global_position, world_pos, gravity_strength, gravity_radius, gravity_min_dist)


func _draw() -> void:
	var c: Color = _ring_color()
	var w: float = BodyClass.PULSAR["width"]
	var r := gravity_radius
	_draw_extra(r, c)
	if is_on and not item_off:
		# 밝은 실선 + 바깥 반투명 띠(글로우). 맥동은 밝기와 굵기로.
		# 닫힌 원은 draw_polyline으로 그린다(draw_arc 0~TAU는 시작·끝 반투명 캡이 겹쳐 이음매가 보인다).
		var pts := PackedVector2Array()
		for i in 97:
			pts.append(Vector2.from_angle(TAU * (i % 96) / 96.0) * r)
		draw_polyline(pts, Color(c, 0.18 + 0.14 * _pulse), w * 4.0, true)
		draw_polyline(pts, Color(c.lightened(0.25 * _pulse), 0.75 + 0.25 * _pulse), w * (1.0 + 0.4 * _pulse), true)
	else:
		var dash := 6.0
		var step := (dash + 14.0) / r
		var a := 0.0
		while a < TAU:
			draw_arc(Vector2.ZERO, r, a, minf(a + dash / r, TAU), 4, Color(c, 0.28), 1.5, true)
			a += step
	if not item_off:
		_draw_countdown(c)


## 남은 때(2026-12-30 사람 "펄서가 어렵다"): 코어 둘레 고리가 켜짐 동안 줄고 꺼짐 동안 차오른다. 다 차면 켜지고 다 비면 꺼진다.
func _draw_countdown(c: Color) -> void:
	var on_f := on_frames()
	var off_f := off_frames()
	if on_f <= 0 or off_f <= 0:
		return
	draw_arc(Vector2.ZERO, COUNT_R, 0.0, TAU, 48, Color(c, 0.16), COUNT_W, true)
	var u := 1.0 - float(_k) / on_f if is_on else float(_k - on_f) / off_f
	if u > 0.0:
		draw_arc(Vector2.ZERO, COUNT_R, -PI / 2.0, -PI / 2.0 + TAU * u, 48, Color(c.lightened(0.35), 1.0 if is_on else 0.6), COUNT_W, true)


## 영향권 링 색(PulsarMs가 덮어씀).
func _ring_color() -> Color:
	return BodyClass.PULSAR["color"]


## 강화판 표시 자리(PulsarMs가 덮어씀). 원본은 없음.
func _draw_extra(_r: float, _c: Color) -> void:
	pass
