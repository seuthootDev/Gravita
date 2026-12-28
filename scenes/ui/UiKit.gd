class_name UiKit
extends RefCounted

## 공용 UI 헬퍼. 손글씨 스타일(설계 `docs/superpowers/specs/2026-12-28-ui-handwriting-design.md`).
## 미드나잇 바탕 + 페리윙클(강조: 선택·진행·출발) + 피치(보조: 별·기록). 게임 속 그림(에셋) 색은 docs/ASSETS.md.
## 색 값의 원본 = 은하 테마 표 GalaxyTheme(T105). 여기 토큰은 그 표를 읽는다.

const GalaxyTheme := preload("res://scenes/core/GalaxyTheme.gd")
const C_BG: Color = GalaxyTheme.MILKYWAY["ui_bg"]
const C_TEXT: Color = GalaxyTheme.MILKYWAY["ui_text"]
const C_MUTED: Color = GalaxyTheme.MILKYWAY["ui_muted"]
const C_DIM: Color = GalaxyTheme.MILKYWAY["ui_dim"]
const C_PERI: Color = GalaxyTheme.MILKYWAY["ui_accent"]
const C_PEACH: Color = GalaxyTheme.MILKYWAY["ui_peach"]
## 격자(흰 7%) / 테두리·구분선(흰 11%).
const C_GRID: Color = GalaxyTheme.MILKYWAY["ui_grid"]
const C_LINE: Color = GalaxyTheme.MILKYWAY["ui_line"]

## 예전 이름(HUD·선택 화면·StageCamera가 쓴다)은 새 토큰으로 잇는다.
## 강조(고른 것·연료·주 버튼) = 피치. 페리윙클은 보조.
const C_SEL := C_PEACH
const C_INK := C_BG
const C_HULL := C_TEXT
const C_ACCENT := C_SEL
## UI 쪽 "좋음" 표시(클리어 등). 게임 속 Goal 그림 색(#7CFFB2)과는 별개.
const C_GOAL := C_PERI
const C_DANGER := Color("#F08A8A")
## 별 = 피치(UI 글자). star_on.svg 그림은 그대로.
const C_STAR := C_PEACH
const TEX_STAR_ON := preload("res://assets/svg/ui/star_on.svg")
const TEX_STAR_OFF := preload("res://assets/svg/ui/star_off.svg")
const TEX_LOCK := preload("res://assets/svg/ui/lock.svg")

## 글꼴: 본문 = Noto Sans, 숫자·라벨 = Noto Sans Mono, 한중일 = Noto Sans KR·JP·SC·TC fallbacks.
## 파일 = assets/fonts/(OFL 서브셋, 시스템 글꼴 대체 끔 — README). 게임 글자가 바뀌면 tools/fonts/subset.py.
## gravita_sans.tres는 프로젝트 기본 글꼴(gui/theme/custom_font)과 같은 인스턴스다.
const FONT_SANS_PATH := "res://assets/fonts/gravita_sans.tres"
const _CJK := {
	"ko": preload("res://assets/fonts/noto_sans_kr.ttf"),
	"ja": preload("res://assets/fonts/noto_sans_jp.ttf"),
	"sc": preload("res://assets/fonts/noto_sans_sc.ttf"),
	"tc": preload("res://assets/fonts/noto_sans_tc.ttf"),
}
const _MONO_FILE := preload("res://assets/fonts/noto_sans_mono.ttf")
static var _sans: FontVariation
static var _mono: FontVariation
static var _hand := {}  # 언어 묶음 -> FontVariation
static var _cjk_regular := {}


static func sans() -> Font:
	if _sans == null:
		apply_locale_fonts()
	return _sans


static func mono() -> Font:
	if _mono == null:
		_mono = FontVariation.new()
		_mono.base_font = _MONO_FILE
		apply_locale_fonts()
	return _mono


## 한중일 fallback 순서 = 지금 언어의 글꼴 먼저(같은 한자 코드포인트를 그 언어 모양으로). 나머지 언어는 한국어 먼저
## (1~90 화면 글자가 아직 한국어 — PLAN TL). GameState가 시작·언어 바뀔 때 부른다.
static func apply_locale_fonts() -> void:
	if _sans == null:
		_sans = load(FONT_SANS_PATH)
	var loc := TranslationServer.get_locale()
	var first := "ko"
	if loc.begins_with("ja"):
		first = "ja"
	elif loc.begins_with("zh"):
		first = "tc" if (loc.contains("TW") or loc.contains("HK") or loc.contains("MO") or loc.contains("Hant")) else "sc"
	var order: Array = {
		"ko": ["ko", "ja", "sc", "tc"], "ja": ["ja", "ko", "sc", "tc"],
		"sc": ["sc", "tc", "ja", "ko"], "tc": ["tc", "sc", "ja", "ko"]}[first]
	var chain: Array[Font] = []
	for k in order:
		chain.append(_regular(k))
	# 맨 끝 = Noto Sans Mono: Noto Sans·한중일에 없는 기호(▸ 등)를 그린다(C17은 이 사슬 전체의 합으로 검사).
	chain.append(_MONO_FILE)
	if _sans.fallbacks != chain:
		_sans.fallbacks = chain
	if _mono != null:
		var mono_chain: Array[Font] = [_sans.base_font]
		mono_chain.append_array(chain.slice(0, chain.size() - 1))
		if _mono.fallbacks != mono_chain:
			_mono.fallbacks = mono_chain


## 한중일 고딕은 가변 글꼴이고 기본 굵기가 100(가장 얇음)이라 보통 굵기(400)로 감싼다.
static func _regular(k: String) -> Font:
	if not _cjk_regular.has(k):
		var f := FontVariation.new()
		f.base_font = _CJK[k]
		f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 400}
		_cjk_regular[k] = f
	return _cjk_regular[k]


## UI 손글씨(사람 2026-12-28: 나눔손글씨 펜, 없는 언어는 비슷한 손글씨). 메뉴·HUD·크레딧이 같이 쓴다.
## 언어마다 [글꼴 파일, 글자 크기 배수(글꼴마다 같은 크기에서 보이는 크기가 달라서 맞춤)].
const _HAND := {
	"ko": ["res://assets/fonts/hand_ko.ttf", 1.55],
	"ja": ["res://assets/fonts/hand_ja.ttf", 1.15],
	"sc": ["res://assets/fonts/hand_sc.ttf", 1.3],
	"tc": ["res://assets/fonts/hand_tc.ttf", 1.05],
	"latin": ["res://assets/fonts/hand_latin.ttf", 1.4],
}


static func _hand_key() -> String:
	var loc := TranslationServer.get_locale()
	if loc.begins_with("ko"):
		return "ko"
	if loc.begins_with("ja"):
		return "ja"
	if loc.begins_with("zh"):
		return "tc" if (loc.contains("TW") or loc.contains("HK") or loc.contains("MO") or loc.contains("Hant")) else "sc"
	return "latin"


## 손글씨 글꼴. 없는 글자 = 나눔손글씨(다른 언어 화면에 남은 한국어) → 고딕.
static func hand_font(key := "") -> FontVariation:
	if key == "":
		key = _hand_key()
	if not _hand.has(key):
		var f := FontVariation.new()
		f.base_font = load(_HAND[key][0])
		var chain: Array[Font] = []
		if key != "ko":
			chain.append(load(_HAND["ko"][0]))
		chain.append(sans())
		f.fallbacks = chain
		_hand[key] = f
	return _hand[key]


## 본문 글꼴 기준 크기 -> 손글씨 크기. 작은 글씨는 읽히게 MIN_HAND까지 키운다.
const MIN_HAND := 14
static func hand_size(size: int, key := "") -> int:
	return roundi(maxi(size, MIN_HAND) * float(_HAND[key if key != "" else _hand_key()][1]))


## 크레딧용 손글씨 라벨(굵은 외곽선). size = 본문 글꼴 기준 크기.
static func hand_label(text: String, size: int, color: Color, centered := false, key := "") -> Label:
	var l := label(text, size, color, centered)
	l.add_theme_font_override("font", hand_font(key))
	l.add_theme_font_size_override("font_size", hand_size(size, key))
	l.add_theme_constant_override("outline_size", 10)  # 큰 기믹 위를 지나도 읽히게
	l.add_theme_color_override("font_outline_color", Color(0.0, 0.0, 0.02, 0.75))
	return l


## 게임 타이틀 GRAVITA(사람 2026-12-28): 어느 언어에서도 나눔손글씨 펜 모양 하나. 시작 메뉴·크레딧 카드가 같이 쓴다.
static func wordmark(size: int, centered := false) -> Label:
	return hand_label("G R A V I T A", size, C_TEXT, centered, "ko")


static func label(text: String, size: int, color := C_TEXT, centered := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", hand_font())
	l.add_theme_font_size_override("font_size", hand_size(size))
	l.add_theme_color_override("font_color", color)
	if centered:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


## 한국어 줄바꿈: 엔진은 한글을 글자마다 끊으므로 폭에 맞춰 낱말 사이에서만 줄을 바꾼다. 다른 언어는 그대로(자동 줄바꿈).
static func wrap_words(text: String, size: int, width: float) -> String:
	if not TranslationServer.get_locale().begins_with("ko"):
		return text
	var f := hand_font()
	var px := hand_size(size)
	var out := ""
	var line := ""
	for w in text.split(" "):
		var next := w if line == "" else line + " " + w
		if line != "" and f.get_string_size(next, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x > width:
			out += line + "\n"
			next = w
		line = next
	return out + line


## 고딕 라벨: 라이선스 전문처럼 길고 작은 글.
static func plain_label(text: String, size: int, color: Color, centered := false) -> Label:
	var l := label(text, size, color, centered)
	l.add_theme_font_override("font", sans())
	l.add_theme_font_size_override("font_size", size)
	return l


## 버튼 스타일: 손그림 테두리. primary = 피치 테두리(주 버튼), 아니면 페리윙클. 고르면 옅게 찬다.
static func style_button(b: Button, font_size := 16, primary := false) -> void:
	b.add_theme_font_override("font", hand_font())
	b.add_theme_font_size_override("font_size", hand_size(font_size))
	var c := C_SEL if primary else C_PERI
	b.add_theme_color_override("font_color", C_TEXT)
	for st in ["font_focus_color", "font_hover_color", "font_hover_pressed_color", "font_pressed_color"]:
		b.add_theme_color_override(st, C_SEL)
	b.add_theme_stylebox_override("normal", HandBox.make(Color(C_BG, 0.85), Color(c, 0.9 if primary else 0.5), 2.0, 6))
	for st in ["hover", "focus"]:
		b.add_theme_stylebox_override(st, HandBox.make(Color(C_SEL, 0.13), C_SEL, 2.5, 6))
	b.add_theme_stylebox_override("pressed", HandBox.make(Color(C_SEL, 0.28), C_SEL, 2.5, 6))
	b.add_theme_color_override("font_disabled_color", Color(C_TEXT, 0.35))
	b.add_theme_stylebox_override("disabled", HandBox.make(Color(C_BG, 0.85), Color(C_TEXT, 0.18), 2.0, 6))


static func button(text: String, cb: Callable, min_size := Vector2(140, 42), primary := false) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = min_size
	style_button(b, 16, primary)
	b.pressed.connect(cb)
	return b


## 테두리 없는 글자 버튼(조작 안내 줄). 포커스를 받지 않는다(Space가 눌러 버림). 올리면 피치.
static func text_button(text: String, size: int, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	style_button(b, size)
	var pad := StyleBoxEmpty.new()
	pad.set_content_margin_all(5)
	for st in ["normal", "hover", "pressed", "focus"]:
		b.add_theme_stylebox_override(st, pad)
	b.pressed.connect(cb)
	return b


## 메뉴 화면 위 줄: 왼쪽 "← 메뉴", 가운데 제목, 오른쪽 수치(별·구조 수). 제목 라벨을 돌려준다.
static func top_bar(parent: Control, back: String, cb: Callable, title: String, right := "") -> Label:
	var b := button(back, cb, Vector2(100, 40))
	b.focus_mode = Control.FOCUS_NONE
	b.position = Vector2(24, 16)
	parent.add_child(b)
	var t := label(title, 28, C_TEXT, true)
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(t)
	t.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	t.offset_top = 6
	if right != "":
		var n := label(right, 17, C_PEACH)
		parent.add_child(n)
		n.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 28)
		n.offset_top = 18
	return t


## 수집품 화면 셋(구조 도감·황도 12궁·우주선 꾸미기)의 탭 줄. current = 지금 화면 번호. Q·E = collection_key.
static func collection_tabs(parent: Control, current: int) -> void:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 26)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(row)
	row.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	row.offset_top = 14
	var names := ["UI_BOOK_TITLE", "UI_ZODIAC", "UI_DRESS"]
	for i in names.size():
		if i > 0:
			row.add_child(label("·", 18, C_DIM))
		var b := text_button(parent.tr(names[i]), 21 if i == current else 16, collection_go.bind(i))
		b.add_theme_color_override("font_color", C_PEACH if i == current else C_MUTED)
		b.disabled = i == current
		b.add_theme_color_override("font_disabled_color", C_PEACH)
		b.add_theme_stylebox_override("disabled", StyleBoxEmpty.new())
		row.add_child(b)


static func collection_go(i: int) -> void:
	[GameState.goto_rescue_book, GameState.goto_zodiac_book, GameState.goto_ship_dress][i].call()


static func collection_key(parent: Control, event: InputEvent, current: int) -> void:
	var k := event as InputEventKey
	if k == null or not k.pressed or k.echo or not (k.keycode in [KEY_Q, KEY_E]):
		return
	parent.get_viewport().set_input_as_handled()
	collection_go(posmod(current + (1 if k.keycode == KEY_E else -1), 3))


static func box(fill: Color, border: Color, border_w: int, radius: int) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = border
	s.set_border_width_all(border_w)
	s.set_corner_radius_all(radius)
	s.anti_aliasing = true
	return s


## 패널(결과 쪽지·정보 패널): 짙은 바탕 + 손그림 테두리.
static func panel_box(pad := 18, border := Color(C_TEXT, 0.5)) -> HandBox:
	return HandBox.make(Color(C_BG, 0.97), border, 2.0, pad)


static func icon(tex: Texture2D, px: int) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.custom_minimum_size = Vector2(px, px)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


## 스테이지 별 1개(얻음 = star_on, 못 얻음 = star_off).
static func star_icon(on: bool, px: int) -> TextureRect:
	return icon(TEX_STAR_ON if on else TEX_STAR_OFF, px)
