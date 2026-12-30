extends Node2D

## 최고 속도 표시(2026-12-31 사람 요청, 보이기만). 우주선 자식. max_speed에 닿아 있는 동안 앞코에 얇은 호 둘
## = "더 빨라지지 않는다". 그때 추진하면(wasted) 호가 살구색으로 또렷해진다 = 연료가 속력이 되지 않는다.
## 값은 물리 프레임이 정한다(결정적, 시뮬 무관).

const C_CAP := Color("#C9C6FF")
const C_WASTE := Color("#FFB98A")
const R := 27.0
const HALF := 0.72  ## 호 반각(rad)

var level := 0.0  ## 0~1
var wasted := false


func set_state(l: float, w: bool) -> void:
	if l == level and w == wasted:
		return
	level = l
	wasted = w
	visible = l > 0.0
	queue_redraw()


func _draw() -> void:
	var c := C_WASTE if wasted else C_CAP
	var a := level * (0.95 if wasted else 0.6)
	draw_arc(Vector2.ZERO, R, -HALF, HALF, 20, Color(c, a * 0.25), 6.0, true)
	draw_arc(Vector2.ZERO, R, -HALF, HALF, 20, Color(c, a), 2.0, true)
	draw_arc(Vector2.ZERO, R + 6.0, -HALF * 0.6, HALF * 0.6, 14, Color(c, a * 0.6), 1.5, true)
