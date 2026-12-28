extends Node2D

## TC 엔딩 크레딧(docs/tasks/TC-credits.md, PLAN TC 절): 150 Goal 흰 번짐 → (흰 화면이 걷히며 줌인) → 시(한 문장씩 제자리에서) →
## 크레딧 카드 (가) → 카메라가 물러나며 지구 → "And now, / home." → 우주선이 지구로 → 흰 빛 → 메뉴.
## 모든 움직임은 자체 프레임 시계 _f(_physics_process, 빨리 감기면 한 물리 프레임에 FAST_STEP) — 실제 시간을 쓰지 않는다.
## 회상 비행(TCb) = world 안 우주선 뒤 _parade(CreditParade.gd, 기믹 표·지나가는 프레임 기준점은 거기). 문장이 나타나는 프레임 = sentence_start.

const SHIP_TEX := preload("res://assets/svg/ship/ship.svg")
const FLAME_TEX := preload("res://assets/svg/ship/flame.svg")
const EARTH_TEX := preload("res://assets/svg/planets/earth.svg")

## 시 줄 키(초안 영어판 원문 = en). 한 묶음 = 한 문장(사람 2026-12-28: 스크롤 대신 한 문장씩 나타났다 사라짐).
## 장 제목은 화면에 안 낸다(사람 결정 2026-12-14). 장 = 문장 0·3·6·9·11에서 시작.
const POEM: Array[Array] = [
	["CREDITS_LINE_01"],
	["CREDITS_LINE_02", "CREDITS_LINE_03"],
	["CREDITS_LINE_04", "CREDITS_LINE_05", "CREDITS_LINE_06"],
	["CREDITS_LINE_11", "CREDITS_LINE_13", "CREDITS_LINE_14"],
	["CREDITS_LINE_17", "CREDITS_LINE_18", "CREDITS_LINE_19"],
	["CREDITS_LINE_21", "CREDITS_LINE_22"],
	["CREDITS_LINE_23", "CREDITS_LINE_25"],
	["CREDITS_LINE_26", "CREDITS_LINE_27"],
	["CREDITS_LINE_28", "CREDITS_LINE_29"],
]

const FAST_STEP := 4           # Space/Enter 누르는 동안 한 물리 프레임에 4프레임
const WHITE_IN_F := 72         # 시작 흰 화면이 걷히는 길이
const ZOOM_IN_F := 108         # 줌인 길이(ease in-out)
const ZOOM_START := 1.0
const ZOOM_FLY := 2.4          # 회상 비행 중 배율
const ZOOM_END := 1.3          # 지구 장면 배율
const SHIP_SCREEN_X := 0.26    # 우주선 화면 x(가운데보다 뒤쪽 — 앞이 트이게, 글 열과 안 겹치게)
## 아무도 안 구했으면(도감 0) 구조 줄과 외계인 장면(CreditsThanks)을 뺀다(사람 2026-12-28).
const RESCUE_I := 4
const RESCUE_NONE := ["CREDITS_LINE_17", "CREDITS_LINE_18_END"]
const POEM_CENTER_X := 0.66    # 글 가운데(우주선 앞쪽, 기믹이 비켜 가는 가운데 길 위)
const SHIP_SPEED := 3.0 / CreditParade.PACE  # 세계 px/프레임(+X). PACE = 천천히 배수(사람 2026-12-28), 아래 문장 시간도 같은 배수
## 문장마다 나타나는 프레임(마지막 = 카드) — 그 글의 기믹이 지나갈 때: 블랙홀·웜홀 / 서리·화염 / 지자기 폭풍~렌즈 / 포대·구조 / 테서랙트 / 강화판. 사이는 글 없이 풍경만.
const POEM_AT: Array[int] = [255, 1130, 2230, 4230, 5560, 7450, 8420, 9307, 10098, 10889]
const SENTENCE_F := 700        # 마지막 줄이 나타난 뒤 머무는 길이
const LINE_STAGGER_F := 75     # 문장 안 줄이 차례로 나타나는 기본 간격
## 줄마다 부르는 기믹이 화면에 들어올 때 나타나게(문장 시작 뒤 프레임): 블랙홀·웜홀 / 화염·서리 / 폭풍·렌즈 / 포대··구조 캡슐.
const LINE_AT := {1: [0, 230], 2: [0, 150, 300], 3: [0, 200, 400], 4: [0, 220, 480]}
const LINE_FADE_F := 80
const LINE_SIZE := 28
const CARD_FADE_F := 60
const CARD_HOLD_F := 1080      # 카드 18초(PLAN 12초 → 느린 비행에 맞춤: 마지막 붕괴 블랙홀이 카드 동안 지나감)
const END_ZOOM_F := 180        # 카드 끝 → 물러나는 줌
const CARD_OUT_AT := 90        # 물러나기 시작 + 이 프레임에 카드 페이드 아웃 시작
const HOME_AT := 180           # 물러나기 시작 + 이 프레임에 "And now, home."
const APPROACH_F := 420        # 카메라가 멈춘 뒤 우주선이 지구에 닿는 길이
const WHITE_OUT_F := 90        # 마지막 흰 빛
const EARTH_SCREEN_X := 0.72
const EARTH_SCALE := 0.8
## 카드 두 판(PLAN TC, 사람이 고름): "a" = 카드만 12초(기본) · "b" = 카드 12초 뒤 카드와 그 아래 라이선스 원문(LicenseText)이 함께 아래→위 스크롤.
const CARD_STYLE := "a"
const LICENSE_SPEED := 2.0     # 카드 (나) 스크롤 화면 px/프레임
const LICENSE_SIZE := 15
const LICENSE_GAP := 60.0      # 카드 아래 → 라이선스 열 첫 줄
const PARADE_TINT := Color(0.86, 0.86, 0.92, 1.0)  # 회상 기믹은 살짝 어둡게(글·우주선이 앞)
const PARADE_TINT_CARD := Color(0.42, 0.42, 0.5, 1.0)  # 카드 동안은 더 어둡게(카드 글이 기믹 위에 놓임)

var ship_texture: Texture2D = SHIP_TEX  # TS(우주선 스킨)가 여기에 고른 스킨을 넣는다
var speed_mult := 1                     # 테스트(FlowRunner)가 크게 줘서 빨리 감음
var card_style := CARD_STYLE            # 스크린샷 도구가 _ready 전에 "b"로 바꿔 (나)를 찍음

var _f := 0
var _card_f := -1               # 카드가 나타나기 시작한 프레임(-1 = 아직)
var _end_f := -1                # 물러나기 시작 프레임
var _stop_cam_x := 0.0
var _ship_stop_x := 0.0
var _earth_x := 0.0
var _arrive_f := -1
var _done := false

var _world: Node2D
var _parade: CreditParade      # TCb: 회상 비행 기믹(우주선 뒤, CreditParade.gd)
var _ship: Node2D
var _ship_sprite: Sprite2D
var _flame: Sprite2D
var _earth: Sprite2D
var _cam: Camera2D
var _stars: Node2D
var _text_layer: CanvasLayer
var _poem: Array[VBoxContainer] = []  # 문장마다 하나
var _card: VBoxContainer
var _home: VBoxContainer
var _lic: VBoxContainer       # 카드 (나)의 라이선스 열(card_style "b"일 때만)
var _hint: Label
var _white: ColorRect


func _ready() -> void:
	var bg_layer := CanvasLayer.new()
	bg_layer.layer = -10
	add_child(bg_layer)
	var bg := ColorRect.new()
	bg.material = load(GameState.SKY_MATERIAL)
	bg.color = UiKit.C_BG
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg_layer.add_child(bg)
	var star_layer := CanvasLayer.new()
	star_layer.layer = -5
	add_child(star_layer)
	_stars = CreditStars.new()
	star_layer.add_child(_stars)

	_world = Node2D.new()
	add_child(_world)
	_parade = CreditParade.new()
	_parade.name = "Parade"
	_parade.modulate = PARADE_TINT
	_world.add_child(_parade)
	_parade.build(_view().x, SHIP_SPEED, SHIP_SCREEN_X, ZOOM_FLY)
	_earth = Sprite2D.new()
	_earth.texture = EARTH_TEX
	_earth.scale = Vector2.ONE * EARTH_SCALE
	_earth.visible = false
	_world.add_child(_earth)
	_ship = Node2D.new()
	_world.add_child(_ship)
	_flame = Sprite2D.new()
	_flame.texture = FLAME_TEX
	_flame.position = Vector2(-31, 0)
	_flame.scale = Vector2(0.6, 0.6)
	_ship.add_child(_flame)
	_ship_sprite = Sprite2D.new()
	_ship_sprite.texture = ship_texture
	_ship_sprite.scale = Vector2(0.6, 0.6)
	_ship.add_child(_ship_sprite)
	_cam = Camera2D.new()
	_world.add_child(_cam)
	_cam.make_current()

	_text_layer = CanvasLayer.new()
	_text_layer.layer = 10
	add_child(_text_layer)
	for i in POEM.size():
		var lines: Array = POEM[i]
		if i == RESCUE_I and GameState.rescue_count() == 0:
			lines = RESCUE_NONE
		var box := VBoxContainer.new()
		box.add_theme_constant_override("separation", 6)
		for key in lines:
			var l := UiKit.hand_label(tr(key), LINE_SIZE, UiKit.C_TEXT, true)
			l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			l.add_theme_color_override("font_outline_color", Color(UiKit.C_BG, 0.9))
			l.add_theme_constant_override("outline_size", 10)
			box.add_child(l)
		_text_layer.add_child(box)
		_poem.append(box)
	_card = _make_card()
	_text_layer.add_child(_card)
	if card_style == "b":
		_lic = _make_license()
		_text_layer.add_child(_lic)
	_home = VBoxContainer.new()
	_home.add_theme_constant_override("separation", 4)
	for key in ["CREDITS_HOME_01", "CREDITS_HOME_02"]:
		_home.add_child(UiKit.hand_label(tr(key), 42, UiKit.C_TEXT, true))
	_home.modulate.a = 0.0
	_text_layer.add_child(_home)
	_hint = UiKit.label(_hint_text(), 13, UiKit.C_DIM)
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_text_layer.add_child(_hint)

	var top := CanvasLayer.new()
	top.layer = 90
	add_child(top)
	_white = ColorRect.new()
	_white.color = Color(1, 1, 1, 1)  # 150 Goal의 흰 번짐(StageBase Whiteout 1)을 그대로 이어받아 시작
	_white.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_white.set_anchors_preset(Control.PRESET_FULL_RECT)
	top.add_child(_white)
	_apply()


func _make_card() -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	var t := UiKit.wordmark(64, true)
	v.add_child(t)
	v.add_child(UiKit.hand_label("Made by seuthootDev", 22, UiKit.C_MUTED, true))
	var gap := Control.new()
	gap.custom_minimum_size = Vector2(0, 26)
	v.add_child(gap)
	for line in [
		"%s — Abstraction" % tr("CREDITS_MUSIC"),
		"Tallbeard Studios · Ruskerdax",
		"The Cynic Project · cynicmusic.com · pixelsphere.org",
		"%s — Kenney · rubberduck" % tr("CREDITS_SOUND"),
		"%s — Godot Engine" % tr("CREDITS_ENGINE"),
	]:
		v.add_child(UiKit.hand_label(line, 20, UiKit.C_TEXT, true))
	v.modulate.a = 0.0
	return v


func _make_license() -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	for sec in LicenseText.sections(false):
		v.add_child(UiKit.label(String(sec[0]), 22, UiKit.C_PEACH))
		(v.get_child(-1) as Label).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		var body := UiKit.plain_label(String(sec[1]), LICENSE_SIZE, UiKit.C_MUTED, true)
		body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		v.add_child(body)
		var gap := Control.new()
		gap.custom_minimum_size.y = 28
		v.add_child(gap)
	v.modulate.a = 0.0
	return v


## 카드 (나): 카드 12초가 끝난 뒤 위로 민 거리(화면 px). (가)면 늘 0.
func _card_lift() -> float:
	if _lic == null or _card_f < 0:
		return 0.0
	return float(maxi(_f - (_card_f + CARD_FADE_F + CARD_HOLD_F), 0)) * LICENSE_SPEED


func _card_hold_done() -> bool:
	if _lic == null:
		return _f >= _card_f + CARD_FADE_F + CARD_HOLD_F
	# (나): 라이선스 열 끝이 화면 위로 빠졌을 때.
	return (_view().y - _card.size.y) * 0.5 + _card.size.y + LICENSE_GAP + _lic.size.y - _card_lift() < 0.0


func _hint_text() -> String:
	var s := tr("CREDITS_HINT_FAST")
	if bool(GameState.get_pref("credits_seen", false)):
		s += "   ·   " + tr("CREDITS_HINT_SKIP")
	return s


func _physics_process(_delta: float) -> void:
	if _done:
		return
	var step := speed_mult * (FAST_STEP if Input.is_action_pressed("ui_accept") else 1)
	for i in step:
		_f += 1
		_tick()
		if _done:
			return
	_apply()


## 테스트·스크린샷용: 프레임 f까지 바로 감는다(레이아웃이 잡힌 뒤 — 한 프레임 이상 지난 뒤 부를 것).
func jump_to(f: int) -> void:
	while _f < f and not _done:
		_f += 1
		_tick()
	if not _done:
		_apply()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") and bool(GameState.get_pref("credits_seen", false)):
		get_viewport().set_input_as_handled()
		_finish()


## 한 프레임의 상태 결정(시점 표시만 — 그리기는 _apply).
func _tick() -> void:
	if _card_f < 0 and _f >= sentence_start(POEM.size()):
		_card_f = _f
	if _card_f >= 0 and _end_f < 0 and _card_hold_done():
		_end_f = _f
		var w := _view().x
		_ship_stop_x = _ship_x_fly(_end_f + END_ZOOM_F)
		_stop_cam_x = _ship_stop_x + (0.5 - SHIP_SCREEN_X) * w / ZOOM_END
		_earth_x = _stop_cam_x + (EARTH_SCREEN_X - 0.5) * w / ZOOM_END
	if _end_f >= 0 and _arrive_f < 0 and _f >= _end_f + END_ZOOM_F + APPROACH_F:
		_arrive_f = _f
	if _arrive_f >= 0 and _f >= _arrive_f + 30 + WHITE_OUT_F:
		_finish()


func _finish() -> void:
	if _done:
		return
	_done = true
	GameState.set_pref("credits_seen", true)
	GameState.goto_menu()


func _view() -> Vector2:
	return get_viewport_rect().size


static func _ease(t: float) -> float:
	t = clampf(t, 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)


func _ship_x_fly(f: int) -> float:
	return SHIP_SPEED * f


func _zoom() -> float:
	if _end_f >= 0:
		return lerpf(ZOOM_FLY, ZOOM_END, _ease(float(_f - _end_f) / END_ZOOM_F))
	return lerpf(ZOOM_START, ZOOM_FLY, _ease(float(_f) / ZOOM_IN_F))


## 문장 i가 나타나기 시작하는 프레임(i = POEM.size()면 시가 다 끝난 프레임).
static func _line_at(i: int, k: int) -> int:
	return LINE_AT[i][k] if LINE_AT.has(i) else LINE_STAGGER_F * k


static func sentence_start(i: int) -> int:
	return POEM_AT[i]


func _apply() -> void:
	var w := _view()
	var z := _zoom()
	var sx := _ship_x_fly(_f)
	var sscale := 1.0
	var salpha := 1.0
	var cam_x := sx + (0.5 - SHIP_SCREEN_X) * w.x / z
	if _end_f >= 0 and _f >= _end_f + END_ZOOM_F:
		cam_x = _stop_cam_x
		var u := float(_f - _end_f - END_ZOOM_F) / APPROACH_F
		var e := 1.0 - pow(1.0 - clampf(u, 0.0, 1.0), 2.0)  # ease-out: 지구에 가까워질수록 느려짐
		sx = lerpf(_ship_stop_x, _earth_x, e)
		sscale = lerpf(1.0, 0.06, e)
		salpha = clampf((1.0 - u) / 0.25, 0.0, 1.0)
	_ship.position = Vector2(sx, 0.0)
	_ship.scale = Vector2.ONE * sscale
	_ship.modulate.a = salpha
	_flame.scale = Vector2(0.6 * (1.0 + 0.10 * sin(_f * 0.9)), 0.6 * (1.0 + 0.06 * sin(_f * 1.7)))
	_cam.zoom = Vector2.ONE * z
	_cam.position = Vector2(cam_x, 0.0)
	_parade.tick(_f, cam_x)
	_earth.visible = _end_f >= 0
	_earth.position = Vector2(_earth_x, 0.0)
	_earth.rotation = 0.0 if _end_f < 0 else 0.0004 * (_f - _end_f)
	(_stars as CreditStars).cam_x = cam_x * z
	_stars.queue_redraw()

	var poem_w := minf(w.x * 0.62, 760.0)
	var poem_x := w.x * POEM_CENTER_X - poem_w * 0.5
	for i in _poem.size():
		var box := _poem[i]
		var a := sentence_start(i)
		var b := mini(a + _line_at(i, box.get_child_count() - 1) + SENTENCE_F, sentence_start(i + 1))
		box.visible = _f >= a and _f < b
		if not box.visible:
			continue
		box.size = Vector2(poem_w, 0.0)
		box.position = Vector2(poem_x, (w.y - box.size.y) * 0.5)
		box.modulate.a = _ease(float(b - _f) / LINE_FADE_F)
		for k in box.get_child_count():
			(box.get_child(k) as Label).modulate.a = _ease(float(_f - a - _line_at(i, k)) / LINE_FADE_F)
	var ca := 0.0
	if _card_f >= 0:
		ca = clampf(float(_f - _card_f) / CARD_FADE_F, 0.0, 1.0)
		if _end_f >= 0:
			ca = minf(ca, 1.0 - clampf(float(_f - _end_f - CARD_OUT_AT) / CARD_FADE_F, 0.0, 1.0))
	_card.modulate.a = ca
	_parade.modulate = PARADE_TINT.lerp(PARADE_TINT_CARD, ca)
	_card.size.x = w.x
	_card.position = Vector2(0.0, (w.y - _card.size.y) * 0.5 - _card_lift())
	if _lic != null:
		_lic.modulate.a = ca
		_lic.size.x = poem_w  # 시 열과 같은 자리(우주선 앞) — 가운데 넓은 열은 우주선 위를 지나감(TCc 리뷰)
		_lic.position = Vector2(poem_x, _card.position.y + _card.size.y + LICENSE_GAP)
	_home.modulate.a = 0.0 if _end_f < 0 else clampf(float(_f - _end_f - HOME_AT) / 90.0, 0.0, 1.0)
	_home.size.x = w.x
	_home.position = Vector2(0.0, w.y * 0.16)
	_hint.size = Vector2(w.x - 24.0, 20.0)
	_hint.position = Vector2(0.0, w.y - 30.0)
	_hint.modulate.a = 0.0 if _end_f >= 0 else 0.55

	var white := 1.0 - clampf(float(_f) / WHITE_IN_F, 0.0, 1.0)
	if _arrive_f >= 0:
		white = clampf(float(_f - _arrive_f - 30) / WHITE_OUT_F, 0.0, 1.0)
	_white.color.a = white


## 별 점 세 겹 패럴랙스(화면 좌표, 결정적 난수). cam_x = 카메라 x × 배율(화면 px).
class CreditStars extends Node2D:
	const LAYERS := [[70, 1.0, 0.10, 0.35], [45, 1.5, 0.25, 0.55], [24, 2.2, 0.55, 0.8]]  # 개수·반지름·패럴랙스·밝기
	var cam_x := 0.0
	var _pts: Array = []

	func _ready() -> void:
		var rng := RandomNumberGenerator.new()
		rng.seed = 150
		for li in LAYERS.size():
			var arr: Array[Vector2] = []
			for i in int(LAYERS[li][0]):
				arr.append(Vector2(rng.randf(), rng.randf()))
			_pts.append(arr)

	func _draw() -> void:
		var vs := get_viewport_rect().size
		for li in LAYERS.size():
			var r: float = LAYERS[li][1]
			var par: float = LAYERS[li][2]
			var c := Color(0.85, 0.9, 1.0, float(LAYERS[li][3]))
			for p in _pts[li]:
				var x := fposmod(p.x * vs.x - cam_x * par, vs.x)
				draw_circle(Vector2(x, p.y * vs.y), r, c)
