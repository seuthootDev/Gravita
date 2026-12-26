extends Node2D

## 반사판(T23): 닿으면 죽지 않고 튕긴다. 판 = 이 노드의 x축 방향 선분(길이 `length`, 노드 rotation으로 기울인다).
## StageBase가 출발 뒤 매 프레임 ship.sim_step 바로 다음에 ship_contact()를 부른다(Area 지연 없음, 시뮬 sim11과 같은 식).
## 판정(T15c 선체 캡슐): 선체 축 선분과 판 선분 거리 < 선체 반지름 + 판 반두께. 거리 = 끝점 4개의 점-선분 거리 최솟값
## (한 프레임 이동 ≤ 6.8px < 접촉 9px라 두 선분은 교차하지 않는다). 법선 = 판 쪽 가장 가까운 점 → 선체 쪽 점.
## 다가올 때(v·n < 0)만 반사: v = (v − 2(v·n)n) × REFLECTOR_DAMP, 겹친 만큼 밀어내고, 회전 = 속도 방향.

## 판 길이(px). 그림(reflector.svg)은 길이 120 기준으로 가로만 늘린다.
@export var length := 120.0

const SVG_LENGTH := 120.0
const FLASH_FRAMES := 12

var hits := 0
var _hit_frame := -1000
var _hit_local := Vector2.ZERO
var _flash := 0.0


func _ready() -> void:
	add_to_group("ship_contact")  # StageBase.CONTACT_GROUP
	add_to_group("sim_mover")
	var sprite := get_node_or_null("Sprite2D") as Sprite2D
	if sprite:
		sprite.scale = Vector2(length / SVG_LENGTH, 1.0)


## 판정·그림에 쓰는 판 길이(원본 = length, 초가속 반사판 T161b가 덮어씀).
func eff_length() -> float:
	return length


func endpoints() -> PackedVector2Array:
	var axis := global_transform.x.normalized() * (eff_length() * 0.5)
	return PackedVector2Array([global_position - axis, global_position + axis])


static func _closest(p: Vector2, a: Vector2, b: Vector2) -> Vector2:
	var ab := b - a
	var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 1e-9), 0.0, 1.0)
	return a + ab * t


func ship_contact(ship: Node2D, frame: int) -> void:
	var dir := Vector2.RIGHT.rotated(ship.rotation)
	var c: Vector2 = ship.global_position + dir * BodyClass.SHIP_HULL_OFFSET_X
	var half := BodyClass.SHIP_HULL_LENGTH * 0.5 - BodyClass.SHIP_HULL_RADIUS
	var h0 := c - dir * half
	var h1 := c + dir * half
	var ends := endpoints()
	var q0 := ends[0]
	var q1 := ends[1]
	# (선체 쪽 점, 판 쪽 점) 후보 4개 중 가장 가까운 쌍
	var pairs := [[h0, _closest(h0, q0, q1)], [h1, _closest(h1, q0, q1)],
		[_closest(q0, h0, h1), q0], [_closest(q1, h0, h1), q1]]
	var best: Array = pairs[0]
	var best_d: float = (best[0] - best[1]).length()
	for i in range(1, 4):
		var d: float = (pairs[i][0] - pairs[i][1]).length()
		if d < best_d:
			best_d = d
			best = pairs[i]
	var contact := BodyClass.SHIP_HULL_RADIUS + BodyClass.REFLECTOR_HALF_THICK
	if best_d >= contact or best_d <= 1e-6:
		return
	var n: Vector2 = (best[0] - best[1]) / best_d
	var v: Vector2 = ship.velocity
	var vn := v.dot(n)
	if vn >= 0.0:
		return
	ship.velocity = _bounce_out(v - 2.0 * vn * n, ship)
	ship.global_position += n * (contact - best_d)
	if ship.velocity.length_squared() > 1.0:
		ship.rotation = ship.velocity.angle()
	hits += 1
	_hit_frame = frame
	_hit_local = to_local(best[1])


## 반사된 속도 → 튕긴 뒤 속도. 원본 = × REFLECTOR_DAMP. 가속 반사판(T136a ReflectorBoost)이 덮어쓴다.
func _bounce_out(v: Vector2, _ship: Node2D) -> Vector2:
	return v * BodyClass.REFLECTOR_DAMP


func sim_tick(t: float) -> void:
	var since := int(round(t * 60.0)) - _hit_frame
	var f := 0.0
	if since >= 0 and since < FLASH_FRAMES:
		f = 1.0 - float(since) / FLASH_FRAMES
	if f != _flash:
		_flash = f
		queue_redraw()


func _draw() -> void:
	if _flash <= 0.0:
		return
	# 섬광: 판 전체를 밝게 덧칠하고 맞은 점에 반투명 원을 겹친다(필터 없이). 그림(Sprite2D)은 show_behind_parent라 섬광이 위에 그려진다.
	var half := eff_length() * 0.5
	draw_line(Vector2(-half, 0), Vector2(half, 0), Color(0.85, 0.97, 1.0, 0.7 * _flash), 6.0, true)
	for i in 3:
		draw_circle(_hit_local, (8.0 + 9.0 * i) * (1.3 - 0.5 * _flash), Color(0.8, 0.96, 1.0, 0.6 * _flash / (i + 1)))
	draw_circle(_hit_local, 4.0 + 3.0 * _flash, Color(1, 1, 1, 0.9 * _flash))
