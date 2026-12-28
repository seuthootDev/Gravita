extends Node2D

## 외계 친구(구조 6마리부터, core/Skins.gd "pet"). StageBase 자식: 우주선 뒤 왼쪽을 조금 늦게 따라다니는 그림. 충돌·물리 없음.
## 능력(연료·보호막)은 StageBase.pet_roll이 정하고, 여기는 cheer()로 기뻐하는 모습만.
## 우주선 그림의 규칙을 따른다: 가스 구름 = 숨김, 렌즈 = 그림 자리, 아인슈타인 링 둘째 상 = 펫도 둘(진짜 자리를 알려 주지 않게).

const HEIGHT := 24.0
const BACK := 38.0
const SIDE := 20.0
const CHEER_SEC := 1.1

var ship: Node2D
var color := Color.WHITE
var _art: Sprite2D
var _twin: Sprite2D
var _aura: Node2D  # 성좌의 빛을 켰을 때만
var _at := Vector2.ZERO
var _t := 0.0
var _cheer := 0.0


func setup(id: String, target: Node2D) -> void:
	name = "Pet"
	ship = target
	z_index = 1
	color = GameState.Skins.find("pet", id).color
	_art = Sprite2D.new()
	_art.texture_filter = GameState.Skins.PET_FILTER
	_art.texture = GameState.Skins.pet_texture(id)
	_art.scale = Vector2.ONE * (HEIGHT / _art.texture.get_size().y)
	add_child(_art)
	_aura = GameState.Skins.dress_pet(_art, GameState.skin("aura") != "")
	_twin = _art.duplicate()
	_twin.visible = false
	add_child(_twin)
	_at = _goal()
	_place()


func cheer() -> void:
	_cheer = CHEER_SEC


func _goal() -> Vector2:
	return ship.global_position + ship.lens_offset + Vector2(-BACK, -SIDE).rotated(ship.rotation + ship.lens_turn)


func _process(delta: float) -> void:
	_t += delta
	var g := _goal()
	# 웜홀·층 이동처럼 우주선이 순간 이동하면 같이 옮긴다.
	_at = g if _at.distance_to(g) > 260.0 else _at.lerp(g, 1.0 - exp(-7.0 * delta))
	var was := _cheer
	_cheer = maxf(0.0, _cheer - delta)
	_place()
	if was > 0.0:
		queue_redraw()


func _place() -> void:
	global_position = _at + Vector2(0, 2.5 * sin(_t * 2.6))
	visible = not ship.cloaked
	modulate.a = ship.modulate.a
	var hop := sin((1.0 - _cheer / CHEER_SEC) * PI * 3.0) if _cheer > 0.0 else 0.0
	_art.position = Vector2(0, -7.0 * absf(hop))
	_art.rotation = 0.35 * hop
	if _aura != null:
		_aura.set_heading(ship.rotation + ship.lens_turn - _art.rotation)
	_twin.visible = ship.ghost_on
	if _twin.visible:
		_twin.position = _art.position + ship.ghost_shift
		_twin.rotation = _art.rotation


func _draw() -> void:
	if _cheer <= 0.0:
		return
	var u := 1.0 - _cheer / CHEER_SEC
	for c: Vector2 in ([Vector2.ZERO, ship.ghost_shift] if ship.ghost_on else [Vector2.ZERO]):
		draw_circle(c, 15.0, Color(color, 0.22 * (1.0 - u)))
		draw_arc(c, 14.0 + 24.0 * u, 0.0, TAU, 40, Color(color, 0.8 * (1.0 - u)), 2.0, true)
		# 도움이 건너가는 빛: 펫 → 우주선으로 휘어 흐르는 그 친구 색 알갱이와 옅은 줄기.
		var to: Vector2 = c + ship.global_position + ship.lens_offset - global_position
		var mid: Vector2 = (c + to) * 0.5 + (to - c).orthogonal() * 0.35
		var pts := PackedVector2Array()
		for i in 17:
			var q := i / 16.0
			pts.append(c.lerp(mid, q).lerp(mid.lerp(to, q), q))
		draw_polyline(pts, Color(color, 0.35 * (1.0 - u)), 3.0, true)
		for i in 6:
			var q := u * 2.2 - i * 0.14
			if q > 0.0 and q < 1.0:
				draw_circle(c.lerp(mid, q).lerp(mid.lerp(to, q), q), 3.0 - 0.3 * i, Color(color.lerp(Color.WHITE, 0.25), 0.95))
		draw_arc(to, 26.0 - 6.0 * u, 0.0, TAU, 40, Color(color, 0.55 * sin(u * PI)), 2.0, true)
