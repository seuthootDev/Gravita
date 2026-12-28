extends Node2D

## 보호막 아이템 연출(T56, 보이기만). 우주선 자식. StageBase가 매 물리 프레임 Ship.show_shield로 상태·frame을 넣는다.
## 걸림(READY) = 숨 쉬는 고리, 깨짐(BROKEN) = 고리 조각이 흩어지고 무적 동안 흐린 고리가 깜빡임, 다 씀(SPENT) = 조각만 마저.
## 상태 값은 StageBase.Shield(NONE 0, READY 1, BROKEN 2, SPENT 3).

const RADIUS := 23.0
const SHARDS := 8
const SHARD_FRAMES := 26
const COLOR := Color("#A9B3FF")

var color := COLOR  # 외계 친구가 막아 준 보호막은 그 친구 색
var state := 0
var frame := 0
var break_frame := -1


func set_state(s: int, f: int, bf: int) -> void:
	if s == state and f == frame and bf == break_frame:
		return
	state = s
	frame = f
	break_frame = bf
	queue_redraw()


func _draw() -> void:
	var c := Vector2(2.0, 0.0)  # 선체 가운데(앞코 쪽으로 조금)
	if state == 1:
		var k := 0.5 + 0.5 * sin(frame * 0.09)
		draw_circle(c, RADIUS, Color(color, 0.07 + 0.04 * k))
		draw_arc(c, RADIUS, 0.0, TAU, 48, Color(color, 0.55 + 0.25 * k), 1.6, true)
		draw_arc(c, RADIUS + 3.0, 0.0, TAU, 48, Color(color, 0.12 + 0.08 * k), 3.0, true)
		return
	if break_frame < 0:
		return
	var age := frame - break_frame
	if state == 2 and color != COLOR:  # 외계 친구의 보호막: 버티는 동안 그 친구 색 막이 꽉 차 보인다
		var p := 0.5 + 0.5 * sin(frame * 0.45)
		draw_circle(c, RADIUS, Color(color, 0.16 + 0.08 * p))
		draw_arc(c, RADIUS, 0.0, TAU, 48, Color(color, 0.75 + 0.2 * p), 2.0, true)
		draw_arc(c, RADIUS + 3.5, 0.0, TAU, 48, Color(color, 0.22), 3.5, true)
	elif state == 2 and posmod(frame, 8) < 4:
		draw_arc(c, RADIUS, 0.0, TAU, 32, Color(color, 0.28), 1.0, true)
	if age < 0 or age >= SHARD_FRAMES:
		return
	var t := float(age) / SHARD_FRAMES
	var r := RADIUS + 26.0 * t
	var a := 1.0 - t
	if age < 4:
		draw_circle(c, RADIUS + 2.0 * age, Color(1, 1, 1, 0.35 * (1.0 - age / 4.0)))
	for i in SHARDS:
		var mid := TAU * i / SHARDS + 0.3 * t
		draw_arc(c, r, mid - 0.22, mid + 0.22, 6, Color(color, a), 2.2 * (1.0 - 0.5 * t), true)
