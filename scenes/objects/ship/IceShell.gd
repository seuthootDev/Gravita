extends Node2D

## 빙결탄 멈춤 표시(T110b, 보이기만). 우주선 자식. 선체를 덮는 연청 육각 얼음 껍질 + 남은 멈춤만큼 줄어드는 호(위에서 시계).
## 모양은 물리 frame과 남은 프레임으로만 바뀐다(결정적, 시뮬 무관). TgfLock(엔진 잠김)과 색·모양으로 갈린다: 잠김 = 흰 끊긴 고리, 멈춤 = 연청 얼음.

const C_ICE := Color(0.72, 0.92, 1.0)
const C_RIM := Color(0.96, 0.98, 1.0)
const R := 21.0

var left := 0
var total := BodyClass.FREEZE_F  # 이번 멈춤 길이(극저온탄 45 — 호가 가득 찬 데서 줄게)
var frame := 0


func set_state(frames_left: int, f: int) -> void:
	if frames_left > left:
		total = maxi(BodyClass.FREEZE_F, frames_left)
	left = frames_left
	frame = f
	queue_redraw()


func _draw() -> void:
	var u := clampf(float(left) / total, 0.0, 1.0)
	# 얼음 껍질: 선체 축(로컬 x)으로 길쭉한 육각. 풀릴 때가 가까우면 옅어진다.
	var a := 0.35 + 0.35 * u
	var pts := PackedVector2Array([Vector2(-20, 0), Vector2(-11, -13), Vector2(13, -13), Vector2(23, 0), Vector2(13, 13), Vector2(-11, 13)])
	draw_colored_polygon(pts, Color(C_ICE, a * 0.6))
	pts.append(pts[0])
	draw_polyline(pts, Color(C_RIM, 0.5 + 0.4 * u), 1.6, true)
	# 결정 금(짧은 선 셋)
	draw_line(Vector2(-6, -13), Vector2(-1, -4), Color(C_RIM, a), 1.0, true)
	draw_line(Vector2(8, 13), Vector2(4, 5), Color(C_RIM, a), 1.0, true)
	draw_line(Vector2(17, -6), Vector2(11, -2), Color(C_RIM, a), 1.0, true)
	# 남은 멈춤 호. 회전하는 우주선 안에서도 화면 위에서 시작하게 부모 회전을 되돌린다.
	var a0: float = -PI / 2.0 - (get_parent() as Node2D).rotation - rotation  # 렌즈 머리 회전(rotation)도 빼서 화면 기준 유지
	draw_arc(Vector2.ZERO, R + 6.0, a0, a0 + TAU * u, 48, Color(C_ICE, 0.25), 6.0, true)
	draw_arc(Vector2.ZERO, R + 6.0, a0, a0 + TAU * u, 48, Color(C_ICE, 0.95), 2.0, true)
