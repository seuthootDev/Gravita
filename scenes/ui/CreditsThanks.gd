extends Node2D
## 엔딩 크레딧 "그 길 위에서 누군가를 구했습니다" 장면(사람 2026-12-28): 구조한 생명체들이 우주선 길 위아래에 늘어서서
## 폴짝거리며 고마워한다(하트 + 말풍선). 그림 = Rescues 표. 도감에 있는(구조한) 것만 나오고, 하나도 없으면 비어 있다(Credits가 구조 줄도 뺀다).
## 시계는 CreditParade의 sim_tick(t)뿐(③-6).

const Rescues := preload("res://scenes/core/Rescues.gd")
const SIZE := 42.0  # 한 마리 크기(세계 px)
const C_HEART := Color(1.0, 0.55, 0.65)
## 설 자리. 가운데 길·글(±55)은 비운다. 말풍선은 BUBBLES 자리에만(위 줄은 머리 위, 아래 줄은 발밑).
const SPOTS: Array[Vector2] = [
	Vector2(-40, -72), Vector2(-15, 78), Vector2(80, -74), Vector2(-95, -94), Vector2(45, 102), Vector2(20, -98),
	Vector2(-72, 102), Vector2(105, 80), Vector2(140, -96), Vector2(-130, 80), Vector2(-150, -70), Vector2(160, 102),
]
const BUBBLES := {0: 5.4, 1: 6.2, 2: 7.0}  # 자리 → 말풍선이 뜨는 때(초)

var _t := 0.0
var _who: Array[Sprite2D] = []
var _bubble := {}


func _ready() -> void:
	add_to_group("sim_mover")
	var ids: Array[int] = []
	for i in Rescues.LIST.size():
		if GameState.is_rescued(Rescues.LIST[i].stage):
			ids.append(i)
	for k in mini(ids.size(), SPOTS.size()):
		var s := Sprite2D.new()
		s.texture = Rescues.texture(ids[k])
		s.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		s.scale = Vector2.ONE * SIZE / s.texture.get_width()
		add_child(s)
		_who.append(s)
		if BUBBLES.has(k):
			_bubble[k] = _make_bubble()
	sim_tick(0.0)


func _make_bubble() -> PanelContainer:
	var p := PanelContainer.new()
	var box := StyleBoxFlat.new()
	box.bg_color = Color(1.0, 0.97, 0.9, 0.95)
	box.set_corner_radius_all(26)
	box.content_margin_left = 22
	box.content_margin_right = 22
	box.content_margin_top = 2
	box.content_margin_bottom = 6
	p.add_theme_stylebox_override("panel", box)
	var l := UiKit.hand_label(tr("CREDITS_THANKS"), 30, UiKit.C_INK, true)
	l.add_theme_constant_override("outline_size", 0)
	p.add_child(l)
	add_child(p)
	return p


func sim_tick(t: float) -> void:
	_t = t
	for k in _who.size():
		var ph := k * 1.7
		var hop := absf(sin(t * 3.2 + ph)) * 7.0
		_who[k].position = SPOTS[k] + Vector2(sin(t * 0.9 + ph) * 3.0, -hop)
		_who[k].rotation = 0.16 * sin(t * 3.2 + ph)
	for k: int in _bubble:
		var b: PanelContainer = _bubble[k]
		var u := clampf((t - float(BUBBLES[k])) / 0.3, 0.0, 1.0)
		b.visible = u > 0.0
		var sc := 0.36 * (u + 0.25 * sin(u * PI))
		b.scale = Vector2.ONE * sc
		var off := Vector2(0, -38.0 if SPOTS[k].y < 0.0 else 34.0)
		b.position = SPOTS[k] + off - b.size * sc * 0.5
	queue_redraw()


## 하트: 말풍선 없는 아이들 머리에서 번갈아 피어올라 사라진다.
func _draw() -> void:
	for k in _who.size():
		if _bubble.has(k):
			continue
		var u := fposmod(_t * 0.55 + k * 0.37, 1.0)
		var a := minf(u * 6.0, 1.0) * (1.0 - u)
		_heart(SPOTS[k] + Vector2(12.0 + 3.0 * sin(_t * 2.0 + k), -18.0 - 22.0 * u), 4.0 + 2.0 * u, Color(C_HEART, a))


func _heart(c: Vector2, r: float, col: Color) -> void:
	var pts := PackedVector2Array()
	for i in 20:
		var a := TAU * i / 20.0
		pts.append(c + Vector2(16.0 * pow(sin(a), 3.0), -(13.0 * cos(a) - 5.0 * cos(2.0 * a) - 2.0 * cos(3.0 * a) - cos(4.0 * a))) * r / 16.0)
	draw_colored_polygon(pts, col)
