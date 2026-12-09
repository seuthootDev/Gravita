extends Node2D

## TGF 추진 잠김 표시(T80, 보이기만). 우주선 자식. 선체 둘레 하얀 끊긴 고리 + 남은 잠김만큼 줄어드는 호(위에서 시계).
## 모양은 물리 frame과 남은 프레임으로만 바뀐다(결정적, 시뮬 무관).

const C_LOCK := Color(0.96, 0.97, 1.0)
const R := 22.0

var left := 0
var frame := 0


func set_state(frames_left: int, f: int) -> void:
	left = frames_left
	frame = f
	queue_redraw()


func _draw() -> void:
	var u := clampf(float(left) / BodyClass.TGF_LOCK_F, 0.0, 1.0)
	# 남은 시간 호(굵고 옅은 + 가는 밝은). 회전하는 우주선 안에서도 화면 위에서 시작하게 부모 회전을 되돌린다.
	var a0: float = -PI / 2.0 - (get_parent() as Node2D).rotation
	draw_arc(Vector2.ZERO, R, a0, a0 + TAU * u, 48, Color(C_LOCK, 0.25), 6.0, true)
	draw_arc(Vector2.ZERO, R, a0, a0 + TAU * u, 48, Color(C_LOCK, 0.9), 2.0, true)
	# 끊긴 바깥 고리(깜빡임) = "엔진이 막혔다".
	var blink := 0.35 + 0.25 * sin(frame * 0.5)
	for i in 6:
		var b := i * TAU / 6.0 + frame * 0.03
		draw_arc(Vector2.ZERO, R + 6.0, b, b + 0.55, 8, Color(C_LOCK, blink), 1.5, true)
