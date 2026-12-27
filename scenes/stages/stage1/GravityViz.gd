extends Node2D

@export var radius := 260.0
@export var dash_color := Color(1, 1, 1, 0.85)
@export var dash_len := 12.0
@export var gap_len := 10.0
@export var width := 2.0

## 점선 하나 = 현(직선) 하나, 원 전체를 draw_multiline 한 번으로(INBOX 2026-12-28 01:20 렉).
## 예전 draw_arc(점마다 12점, 안티앨리어싱)는 r 3230(150 피날레 붕괴 블랙홀)에서 점선 약 900개 × 12점을 매 프레임 다시 만들어
## 피날레 프레임이 21 → 42ms로 늘었다. 점선 14px의 현과 호 차이는 r 100에서도 0.25px 아래라 그림은 같다.
func _draw() -> void:
	if radius <= 1.0:
		return
	var step := (dash_len + gap_len) / radius
	var pts := PackedVector2Array()
	var a := 0.0
	while a < TAU:
		var a2 := minf(a + (dash_len / radius), TAU)
		pts.append(Vector2.from_angle(a) * radius)
		pts.append(Vector2.from_angle(a2) * radius)
		a += step
	draw_multiline(pts, dash_color, width, true)
