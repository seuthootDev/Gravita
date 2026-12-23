extends Node2D

## 충전 정거장(T23): 우주선이 지나가면(중심 거리 < CHARGER_RADIUS + 우주선 Reach) 연료를 지급량 × CHARGER_RATIO만큼
## 채운다(상한 지급량). 한 판에 한 번. 은하수 길을 타는 중에도 준다(T96w, 시뮬 sim27). StageBase가 출발 뒤 매 프레임 ship.sim_step 바로 다음에 ship_contact()를 부른다
## (Area 지연 없음, 시뮬 sim11과 같은 식). 쓰고 나면 빈 그림(charger_empty.svg)으로 바뀐다.
## 테서랙트 칸(사람 2026-12-23, Stage 85): 본 맵 2는 본 맵 1과 독립이라 StageBase._start_main2가 used를 되돌린다.
## 별과 같게(사람 2026-12-23): 본 맵 1·방에서는 자리에 주황 점선 원 + 번개 윤곽만(급유 없음),
## 본 맵 2로 넘어가면 "테서랙트가 만든 정거장"(주황 + 빛 줄 격자 테)이 커지며 나타난다.

const APPEAR_S := 0.4  # StarPickup.APPEAR_S와 같음
const C_TESS := Color(1.0, 0.66, 0.30, 0.8)  # StarPickup.C_TESS와 같은 색

@export var empty_texture: Texture2D

var used := false
@onready var _sprite: Sprite2D = get_node_or_null("Sprite2D")
var _base_scale := Vector2.ONE
var _full_texture: Texture2D
var _appearing := false
var _tess_wait := false  # true = 테서랙트 칸의 본 맵 1·방: 윤곽만, 급유 없음
var _radius := 20.0


func _ready() -> void:
	add_to_group("ship_contact")  # StageBase.CONTACT_GROUP
	add_to_group("ride_contact")  # StageBase.RIDE_CONTACT_GROUP — 은하수 길 위에서도 급유(T96w)
	add_to_group("sim_mover")
	if _sprite:
		_base_scale = _sprite.scale
		_full_texture = _sprite.texture
		if _full_texture:
			_radius = maxf(_full_texture.get_width() * _base_scale.x, _full_texture.get_height() * _base_scale.y) * 0.5
	_hook_tesseract.call_deferred()


## 스테이지 _ready 뒤에 본다(StarPickup과 같은 방식).
func _hook_tesseract() -> void:
	var stage := get_tree().get_first_node_in_group("stage")
	if stage == null or not stage.has_method("has_tesseract") or not stage.has_tesseract():
		return
	if stage.tess_phase == stage.Tess.MAIN2:  # 포인트 강제로 바로 본 맵 2: 나타남 연출 없이 주황 정거장
		_orange_look()
		return
	_tess_wait = true
	if _sprite:
		_sprite.visible = false
	queue_redraw()
	stage.tess_phase_changed.connect(_on_tess_phase)


func _on_tess_phase(phase: int) -> void:
	var stage := get_tree().get_first_node_in_group("stage")
	if stage == null or phase != stage.Tess.MAIN2 or _sprite == null or not _tess_wait:
		return
	_tess_wait = false
	_sprite.visible = true
	queue_redraw()
	_sprite.texture = _full_texture
	_appearing = true
	_sprite.scale = Vector2.ZERO
	_orange_look()


## StarPickup._orange_look과 같은 그림(StageBase._orangeify의 주황 modulate + orange_veil).
func _orange_look() -> void:
	if _sprite == null or _sprite.has_node("OrangeVeil"):
		return
	modulate = Color(1.0, 0.72, 0.42)
	var r := 20.0
	if _sprite.texture:
		r = maxf(_sprite.texture.get_width() * _base_scale.x, _sprite.texture.get_height() * _base_scale.y) * 0.5
	var veil := Sprite2D.new()
	veil.name = "OrangeVeil"
	veil.texture = preload("res://assets/svg/effects/orange_veil.svg")
	veil.scale = Vector2.ONE * ((r + 10.0) / 56.0) / maxf(_base_scale.x, 0.001)
	veil.z_index = 1
	_sprite.add_child(veil)


func ship_contact(ship: Node2D, _frame: int) -> void:
	if used or _tess_wait:
		return
	if ship.global_position.distance_to(global_position) >= BodyClass.CHARGER_RADIUS + BodyClass.SHIP_REACH_RADIUS:
		return
	used = true
	ship.fuel_remaining = minf(ship.fuel_max, ship.fuel_remaining + ship.fuel_max * BodyClass.CHARGER_RATIO)
	if _sprite and empty_texture:
		_sprite.texture = empty_texture


func sim_tick(t: float) -> void:
	if _sprite:
		# 찬 상태는 천천히 맥동, 빈 상태는 멈춤.
		var sc := _base_scale * (1.0 + (0.0 if used else 0.05 * sin(t * 3.0)))
		if _appearing:
			var k := clampf(t / APPEAR_S, 0.0, 1.0)
			if k >= 1.0:
				_appearing = false
			sc *= 1.0 - pow(1.0 - k, 3.0)  # ease-out
		_sprite.scale = sc


func _draw() -> void:
	if not _tess_wait:
		return
	# "여기에 정거장이 생긴다": 주황 점선 원 + 옅은 채움 + 번개 윤곽(StarPickup 윤곽과 같은 색).
	var r := _radius
	draw_circle(Vector2.ZERO, r, Color(C_TESS, 0.10))
	var n := 24
	for i in n:
		if i % 2 == 0:
			draw_arc(Vector2.ZERO, r, TAU * i / n, TAU * (i + 1) / n, 4, C_TESS, 2.0, true)
	var k := r / 20.0
	var bolt := PackedVector2Array([Vector2(3, -12), Vector2(-6, 2), Vector2(0, 2), Vector2(-3, 12), Vector2(6, -2), Vector2(0, -2), Vector2(3, -12)])
	for i in bolt.size():
		bolt[i] *= k
	draw_polyline(bolt, C_TESS, 2.0, true)
