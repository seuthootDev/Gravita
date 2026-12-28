class_name UiKit
extends RefCounted

## 공용 UI 헬퍼. "현대 천문대" 토큰(설계 `docs/superpowers/specs/2026-12-08-ui-observatory-design.md` 1절).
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
const C_INK := C_BG
const C_HULL := C_TEXT
const C_ACCENT := C_PERI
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
static var _sans_light: FontVariation
static var _mono: FontVariation
static var _caps: FontVariation


static func sans() -> Font:
	if _sans == null:
		apply_locale_fonts()
	return _sans


## 큰 제목용 가는 글꼴(로고·스테이지 이름) = Noto Sans wght 300.
static func sans_light() -> Font:
	if _sans_light == null:
		_sans_light = FontVariation.new()
		_sans_light.base_font = sans().base_font
		_sans_light.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 300}
		apply_locale_fonts()
	return _sans_light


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
		chain.append(_CJK[k])
	# 맨 끝 = Noto Sans Mono: Noto Sans·한중일에 없는 기호(▸ 등)를 그린다(C17은 이 사슬 전체의 합으로 검사).
	chain.append(_MONO_FILE)
	if _sans.fallbacks != chain:
		_sans.fallbacks = chain
	if _sans_light != null and _sans_light.fallbacks != chain:
		_sans_light.fallbacks = chain
	if _mono != null:
		var mono_chain: Array[Font] = [_sans.base_font]
		mono_chain.append_array(chain.slice(0, chain.size() - 1))
		if _mono.fallbacks != mono_chain:
			_mono.fallbacks = mono_chain


## 엔딩 크레딧 손글씨(사람 2026-12-28: 나눔손글씨 펜, 없는 언어는 비슷한 손글씨). 메뉴·HUD는 Noto Sans 그대로.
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


## 손글씨 라벨. size = 본문 글꼴 기준 크기(언어별 배수는 여기서).
static func hand_label(text: String, size: int, color: Color, centered := false, key := "") -> Label:
	var h: Array = _HAND[key if key != "" else _hand_key()]
	var f := FontVariation.new()
	f.base_font = load(h[0])
	f.fallbacks = [sans()] as Array[Font]
	var l := label(text, roundi(size * float(h[1])), color, centered)
	l.add_theme_font_override("font", f)
	l.add_theme_constant_override("outline_size", 10)  # 큰 기믹 위를 지나도 읽히게
	l.add_theme_color_override("font_outline_color", Color(0.0, 0.0, 0.02, 0.75))
	return l


## 게임 타이틀 GRAVITA(사람 2026-12-28): 어느 언어에서도 나눔손글씨 펜 모양 하나. 시작 메뉴·크레딧 카드가 같이 쓴다.
static func wordmark(size: int, centered := false) -> Label:
	return hand_label("G R A V I T A", size, C_TEXT, centered, "ko")


## 대문자 라벨(UNIT 04, FUEL): 고정폭 + 넓은 자간.
static func caps_font() -> Font:
	if _caps == null:
		_caps = FontVariation.new()
		_caps.base_font = mono()
		_caps.spacing_glyph = 3
	return _caps


static func label(text: String, size: int, color: Color, centered := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", sans())
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if centered:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


static func mono_label(text: String, size: int, color: Color, centered := false) -> Label:
	var l := label(text, size, color, centered)
	l.add_theme_font_override("font", mono())
	return l


## 작은 대문자 라벨(`UNIT 04 · STAGE 24`).
static func caps_label(text: String, size := 11, color := C_MUTED) -> Label:
	var l := label(text, size, color)
	l.add_theme_font_override("font", caps_font())
	return l


## 가는 큰 제목.
static func title_label(text: String, size: int, color := C_TEXT) -> Label:
	var l := label(text, size, color)
	l.add_theme_font_override("font", sans_light())
	return l


## 버튼 스타일. primary = 채운 페리윙클(주 버튼), 아니면 테두리만(포커스·호버 때 페리윙클).
static func style_button(b: Button, font_size := 16, primary := false) -> void:
	b.add_theme_font_override("font", sans())
	b.add_theme_font_size_override("font_size", font_size)
	if primary:
		for st in ["font_color", "font_focus_color", "font_hover_color", "font_pressed_color", "font_hover_pressed_color"]:
			b.add_theme_color_override(st, C_BG)
		b.add_theme_stylebox_override("normal", box(C_PERI, C_PERI, 1, 3))
		b.add_theme_stylebox_override("hover", box(C_PERI.lightened(0.12), C_PERI.lightened(0.12), 1, 3))
		b.add_theme_stylebox_override("focus", box(C_PERI.lightened(0.12), C_TEXT, 1, 3))
		b.add_theme_stylebox_override("pressed", box(C_PERI.darkened(0.15), C_PERI, 1, 3))
	else:
		b.add_theme_color_override("font_color", C_TEXT)
		for st in ["font_focus_color", "font_hover_color", "font_hover_pressed_color"]:
			b.add_theme_color_override(st, C_PERI)
		b.add_theme_color_override("font_pressed_color", C_BG)
		b.add_theme_stylebox_override("normal", box(Color(C_BG, 0.85), C_LINE, 1, 3))
		b.add_theme_stylebox_override("hover", box(Color(C_PERI, 0.10), C_PERI, 1, 3))
		b.add_theme_stylebox_override("focus", box(Color(C_PERI, 0.10), C_PERI, 1, 3))
		b.add_theme_stylebox_override("pressed", box(C_PERI, C_PERI, 1, 3))
	b.add_theme_color_override("font_disabled_color", Color(C_TEXT, 0.35))
	b.add_theme_stylebox_override("disabled", box(Color(C_BG, 0.85), Color(C_LINE, 0.06), 1, 3))


static func button(text: String, cb: Callable, min_size := Vector2(140, 42), primary := false) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = min_size
	style_button(b, 16, primary)
	b.pressed.connect(cb)
	return b


static func box(fill: Color, border: Color, border_w: int, radius: int) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = fill
	s.border_color = border
	s.set_border_width_all(border_w)
	s.set_corner_radius_all(radius)
	s.anti_aliasing = true
	return s


## 패널(결과 카드·정보 패널): 바탕 90% + 흰 11% 테두리, 각진 모서리.
static func panel_box(pad := 18) -> StyleBoxFlat:
	var s := box(Color(C_BG, 0.92), C_LINE, 1, 2)
	s.set_content_margin_all(pad)
	return s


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
