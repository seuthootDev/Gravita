extends Area2D

## 스테이지마다 1개 두는 별. 물리 영향 없음(중력·충돌 없음). 비행 중 우주선이 닿으면 먹은 상태가 되고 사라진다.
## 먹은 채로 Goal에 닿아야 별이 기록된다(StageBase.win). 출발 전에는 StageBase.collect_star()가 무시한다.
## 연출(회전·맥동)은 sim_tick(t)으로만 움직인다(결정성 규칙).
## 테서랙트 칸(INBOX 2026-12-17 17:10): 본 맵 1·방에서는 별 자리에 주황 점선 윤곽만(테서랙트가 만드는 것),
## 본 맵 2로 넘어가면(어느 포인트든) "테서랙트가 만든 별"(주황 + 빛 줄 격자 테)이 나타난다. 먹는 규칙은 그대로(collect_star가 본 맵 2만 받음) — 그림만.

const C_TESS := Color(1.0, 0.66, 0.30, 0.8)  # TessOutline.C와 같은 색
const APPEAR_S := 0.4  # 본 맵 2에서 별이 커지며 나타나는 시간(초, sim_time 기준)

@onready var _sprite: Sprite2D = $Sprite2D
var _base_scale := Vector2.ONE
var _tess_wait := false  # true = 본 맵 1·방: 윤곽만
var _appearing := false  # 본 맵 2 첫 APPEAR_S초
var _radius := 20.0


func _ready() -> void:
	add_to_group("sim_mover")
	_base_scale = _sprite.scale
	if _sprite.texture:
		_radius = maxf(_sprite.texture.get_width() * _base_scale.x, _sprite.texture.get_height() * _base_scale.y) * 0.5
	collision_mask = BodyClass.REACH_LAYER  # 우주선 Reach Area를 본다(T15c)
	area_entered.connect(_on_area_entered)
	_hook_tesseract.call_deferred()


## 스테이지 _ready 뒤에 본다(자식이 먼저 준비되므로 미룸).
func _hook_tesseract() -> void:
	var stage := get_tree().get_first_node_in_group("stage")
	if stage == null or not stage.has_method("has_tesseract") or not stage.has_tesseract():
		return
	if stage.tess_phase == stage.Tess.MAIN2:  # 포인트 강제로 바로 본 맵 2에서 시작: 나타남 연출 없이 주황 별
		_orange_look()
		return
	_tess_wait = true
	_sprite.visible = false
	queue_redraw()
	stage.tess_phase_changed.connect(_on_tess_phase)


func _on_tess_phase(phase: int) -> void:
	var stage := get_tree().get_first_node_in_group("stage")
	if stage == null or phase != stage.Tess.MAIN2 or not _tess_wait:
		return
	_tess_wait = false
	_appearing = true
	_sprite.visible = true
	_sprite.scale = Vector2.ZERO
	_orange_look()
	queue_redraw()


## "테서랙트가 만든 별" 외형(사람 2026-12-17): 오렌지 요소와 같은 주황 modulate + 빛 줄 격자 테(StageBase._orangeify와 같은 그림).
## 테는 _sprite 자식이라 별과 함께 커지고 돌고, 먹으면 함께 사라진다.
func _orange_look() -> void:
	modulate = Color(1.0, 0.72, 0.42)
	var veil := Sprite2D.new()
	veil.name = "OrangeVeil"
	veil.texture = preload("res://assets/svg/effects/orange_veil.svg")
	veil.scale = Vector2.ONE * ((_radius + 10.0) / 56.0) / maxf(_base_scale.x, 0.001)
	veil.z_index = 1
	_sprite.add_child(veil)


func sim_tick(t: float) -> void:
	if _tess_wait:
		return
	_sprite.rotation = t * 0.3
	var s := _base_scale * (1.0 + 0.06 * sin(t * 2.0))
	if _appearing:
		var k := clampf(t / APPEAR_S, 0.0, 1.0)
		if k >= 1.0:
			_appearing = false
		s *= 1.0 - pow(1.0 - k, 3.0)  # ease-out
	_sprite.scale = s


func _draw() -> void:
	if not _tess_wait:
		return
	# 별 모양 점선(꼭짓점 5개 + 안쪽 5개)과 옅은 채움 — "여기에 별이 생긴다".
	var pts := PackedVector2Array()
	for i in 11:
		var a := -PI / 2.0 + TAU * float(i % 10) / 10.0
		var r := _radius if i % 2 == 0 else _radius * 0.45
		pts.append(Vector2(cos(a), sin(a)) * r)
	draw_colored_polygon(pts.slice(0, 10), Color(C_TESS, 0.10))
	for i in pts.size() - 1:
		var a := pts[i]
		var b := pts[i + 1]
		var n := maxi(2, int(a.distance_to(b) / 6.0))
		for k in n:
			if k % 2 == 0:
				draw_line(a.lerp(b, float(k) / n), a.lerp(b, float(k + 1) / n), C_TESS, 2.0, true)


func _on_area_entered(area: Area2D) -> void:
	var stage := get_tree().get_first_node_in_group("stage")
	if stage and area == stage.ship.reach and stage.collect_star():
		_sprite.visible = false
		set_deferred("monitoring", false)
