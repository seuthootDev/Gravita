class_name UiKit
extends RefCounted

## 공용 UI 헬퍼. 색은 docs/ASSETS.md 팔레트 토큰.

const C_INK := Color("#0B1020")
const C_HULL := Color("#D8DEE9")
const C_ACCENT := Color("#4FD1FF")
const C_GOAL := Color("#7CFFB2")
const C_DANGER := Color("#FF4D6D")
const TEX_STAR_ON := preload("res://assets/svg/ui/star_on.svg")
const TEX_STAR_OFF := preload("res://assets/svg/ui/star_off.svg")
const TEX_LOCK := preload("res://assets/svg/ui/lock.svg")


static func label(text: String, size: int, color: Color, centered := false) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	if centered:
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	return l


## 패널·결과 화면 공용 버튼 스타일을 b에 입힌다.
static func style_button(b: Button, font_size := 18) -> void:
	b.add_theme_font_size_override("font_size", font_size)
	b.add_theme_color_override("font_color", C_HULL)
	b.add_theme_color_override("font_focus_color", C_INK)
	b.add_theme_color_override("font_hover_color", C_INK)
	b.add_theme_color_override("font_pressed_color", C_INK)
	b.add_theme_color_override("font_disabled_color", Color(C_HULL, 0.4))
	b.add_theme_stylebox_override("normal", box(Color(C_INK, 0.9), Color(C_ACCENT, 0.7), 2, 8))
	b.add_theme_stylebox_override("hover", box(C_ACCENT, C_ACCENT, 2, 8))
	b.add_theme_stylebox_override("focus", box(C_ACCENT, C_HULL, 2, 8))
	b.add_theme_stylebox_override("pressed", box(C_ACCENT.darkened(0.2), C_ACCENT, 2, 8))
	b.add_theme_stylebox_override("disabled", box(Color(C_INK, 0.9), Color(C_ACCENT, 0.3), 2, 8))


static func button(text: String, cb: Callable, min_size := Vector2(140, 42)) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = min_size
	style_button(b)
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


static func icon(tex: Texture2D, px: int) -> TextureRect:
	var t := TextureRect.new()
	t.texture = tex
	t.custom_minimum_size = Vector2(px, px)
	t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	t.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return t


static func star_row(stars: int, px: int) -> HBoxContainer:
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", maxi(2, px / 4))
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for i in 3:
		row.add_child(icon(TEX_STAR_ON if i < stars else TEX_STAR_OFF, px))
	return row
