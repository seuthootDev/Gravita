extends Node2D

## 짝 웜홀 두 끝점을 잇는 옅은 점선. "이 둘이 연결돼 있다"를 보여 주는 장식(충돌·물리 없음, 움직이지 않음).
## 스테이지 루트의 직접 자식으로 두고 position은 (0,0)으로 둔다.

@export var a_path: NodePath
@export var b_path: NodePath
## 끝점 그림과 겹치지 않도록 양 끝에서 잘라 내는 길이(px).
@export var end_gap := 34.0
## 웜홀 쌍 색(T18): 0 = 파랑(`wormhole.svg`), 1 = 주황(`wormhole_amber.svg`). 끝점 그림과 같은 색을 고른다.
@export_enum("Blue", "Amber") var pair_style := 0
const PAIR_COLORS := [Color(0.31, 0.82, 1.0, 0.35), Color(1.0, 0.71, 0.28, 0.4)]
var dash_color := Color(0.31, 0.82, 1.0, 0.35)
@export var dash_len := 10.0
@export var gap_len := 12.0
@export var width := 2.0


func _ready() -> void:
	dash_color = PAIR_COLORS[pair_style]
	z_index = -1
	queue_redraw()


func _draw() -> void:
	var a := get_node_or_null(a_path) as Node2D
	var b := get_node_or_null(b_path) as Node2D
	if a == null or b == null:
		return
	var p := to_local(a.global_position)
	var q := to_local(b.global_position)
	var dir := (q - p).normalized()
	var total := p.distance_to(q) - end_gap * 2.0
	var t := 0.0
	while t < total:
		var s := p + dir * (end_gap + t)
		var e := p + dir * (end_gap + minf(t + dash_len, total))
		draw_line(s, e, dash_color, width, true)
		t += dash_len + gap_len
