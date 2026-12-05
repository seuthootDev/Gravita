class_name ItemMark
extends Node2D

## T20: 중력원(gravity_source)의 자식으로 붙는 표시. HUD가 만들고 값만 바꾼다.
## - 걸린 아이템: 아이템 색 링(몸체 반경 + RING_GAP) + 오른쪽 위 아이콘. 비행 중에도 남는다.
## - 대상 커서(Tab)·마우스 오버: 흰 점선 링(준비 단계에서만).
## 위치는 부모를 따라간다(직접 움직이지 않는다 — sim_time 규칙과 무관).

const RING_GAP := 9.0
const CURSOR_GAP := 17.0
const ICON_PX := 26.0
const DASHES := 20

var body_radius := 20.0
var item := "":
	set(v):
		item = v
		# T21: 텍스처를 멤버로 붙잡는다. _draw의 지역 변수만 있으면 출발 때 아이템 바(다른 참조)가
		# 지워지는 순간 텍스처가 해제되고, 캔버스가 해제된 RID를 그려 흰 사각형이 된다.
		_icon = (load(GameState.ITEMS[v].icon) as Texture2D) if GameState.ITEMS.has(v) else null
		queue_redraw()
		_show_gravity_removed(v == "gravity_off")
var _icon: Texture2D = null
var cursor := false:
	set(v):
		cursor = v
		queue_redraw()
var hover := false:
	set(v):
		hover = v
		queue_redraw()


func _ready() -> void:
	z_index = 20


## T29: 중력 제거가 걸린 천체는 영향권 링이 "당기지 않음"으로 보이게 한다(보이기 전용, 판정·시뮬과 무관).
## 펄서는 늘 꺼짐 모양(점선), 행성·위성·블랙홀은 GravityViz를 흐리게.
func _show_gravity_removed(on: bool) -> void:
	var p := get_parent()
	if p == null:
		return
	if "item_off" in p:
		p.item_off = on
	var viz := p.get_node_or_null("GravityViz") as CanvasItem
	if viz:
		viz.modulate.a = 0.25 if on else 1.0


func _draw() -> void:
	if item != "" and GameState.ITEMS.has(item) and _icon:
		var c: Color = GameState.ITEMS[item].color
		var r := body_radius + RING_GAP
		draw_arc(Vector2.ZERO, r + 3.0, 0.0, TAU, 64, Color(c, 0.25), 6.0, true)
		draw_arc(Vector2.ZERO, r, 0.0, TAU, 64, c, 3.0, true)
		var at := Vector2(1, -1).normalized() * (r + 4.0)
		draw_texture_rect(_icon,Rect2(at - Vector2(ICON_PX, ICON_PX) * 0.5, Vector2(ICON_PX, ICON_PX)), false)
	if cursor or hover:
		var rc := body_radius + CURSOR_GAP + (6.0 if item != "" else 0.0)
		var col := Color(UiKit.C_HULL, 0.95 if cursor else 0.55)
		var step := TAU / DASHES
		for i in DASHES:
			draw_arc(Vector2.ZERO, rc, i * step, i * step + step * 0.55, 6, col, 2.0, true)
