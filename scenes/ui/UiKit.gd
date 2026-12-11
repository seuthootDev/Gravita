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

## 글꼴: 본문 = 가는 고딕, 숫자·라벨 = 고정폭. 지금은 시스템 글꼴(출시 전 OFL 글꼴 파일을 assets/fonts/에 넣는다).
static var _sans: SystemFont
static var _sans_light: SystemFont
static var _mono: SystemFont
static var _caps: FontVariation


static func sans() -> Font:
	if _sans == null:
		_sans = SystemFont.new()
		_sans.font_names = PackedStringArray(["Pretendard", "Malgun Gothic", "Noto Sans KR", "Apple SD Gothic Neo"])
	return _sans


## 큰 제목용 가는 글꼴(로고·스테이지 이름).
static func sans_light() -> Font:
	if _sans_light == null:
		_sans_light = SystemFont.new()
		_sans_light.font_names = PackedStringArray(["Pretendard Light", "Malgun Gothic Semilight", "Pretendard", "Malgun Gothic"])
		_sans_light.font_weight = 300
	return _sans_light


static func mono() -> Font:
	if _mono == null:
		_mono = SystemFont.new()
		_mono.font_names = PackedStringArray(["JetBrains Mono", "D2Coding", "Consolas", "Menlo"])
	return _mono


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
