extends Node2D

## 황도 12궁 별자리 한 곳(표 core/Zodiac.gd). StageBase가 표에 있는 스테이지에만 붙인다. 물리·판정 없음(보기만).
## 찾기 전 = 배경의 밝은 별(starfield_bg.gdshader bright_star)과 같은 모양 식 + 옅은 금빛 + 조금 더 밝게(사람 2026-12-28 "나").
## 찾은 뒤 = 더 밝은 별 + 잇는 선 + 문양.

const Zodiac := preload("res://scenes/core/Zodiac.gd")
const TINT := Color("#FFE3A0")
const LINE := Color(1.0, 0.86, 0.5)
const GAIN_HIDDEN := 1.05
const GAIN_FOUND := 1.7
const VARY := [1.0, 0.72, 0.86, 0.6]  # 별마다 밝기를 다르게
const REVEAL_SEC := 1.3
const STAR_PX := 64.0
const SHADER := "shader_type canvas_item;
render_mode blend_add, unshaded;
uniform float gain;
uniform float seed;
uniform vec4 tint : source_color;
void fragment() {
	vec2 d = (UV - 0.5) * 64.0 / 72.0;
	float r = length(d);
	float core = smoothstep(0.032, 0.008, r);
	float glow = exp(-r * 16.0) * 0.38;
	float spike = (exp(-abs(d.x) * 140.0) * exp(-abs(d.y) * 14.0) + exp(-abs(d.y) * 140.0) * exp(-abs(d.x) * 14.0)) * 0.6;
	float edge = smoothstep(0.5, 0.36, length(UV - 0.5));
	COLOR = vec4(tint.rgb * (core * 1.2 + glow + spike) * (0.72 + 0.28 * sin(TIME * 1.7 + seed)) * gain * edge, 1.0);
}"

var index := 0
var _mats: Array[ShaderMaterial] = []
var _t := 0.0  # 0 = 찾기 전, 1 = 다 이어짐
var _playing := false
static var _shader: Shader
static var _tex: ImageTexture


func setup(i: int, found: bool) -> void:
	index = i
	name = "ZodiacSpot"
	position = Zodiac.LIST[i].at
	z_index = -1  # 천체·우주선 아래, 배경 위
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SHADER
		var img := Image.create(1, 1, false, Image.FORMAT_RGBA8)
		img.fill(Color.WHITE)
		_tex = ImageTexture.create_from_image(img)
	for k in Zodiac.LIST[i].stars.size():
		var s := Sprite2D.new()
		s.texture = _tex
		s.scale = Vector2.ONE * STAR_PX
		s.position = Zodiac.star(i, k) * Zodiac.SCALE
		var m := ShaderMaterial.new()
		m.shader = _shader
		m.set_shader_parameter("tint", TINT)
		m.set_shader_parameter("seed", 1.2 + k * 0.35)
		s.material = m
		add_child(s)
		_mats.append(m)
	_show(1.0 if found else 0.0)
	set_process(false)


## 찾은 순간의 연출 시작.
func reveal() -> void:
	_t = 0.0
	_playing = true
	set_process(true)


## 연출을 끝까지 건너뛴다.
func finish_reveal() -> void:
	_playing = false
	set_process(false)
	_show(1.0)


## 연출이 시작된 뒤 지난 시간(초).
func elapsed() -> float:
	return _t * REVEAL_SEC


func is_revealing() -> bool:
	return _playing


func _process(delta: float) -> void:
	_show(minf(_t + delta / REVEAL_SEC, 1.0))
	if _t >= 1.0:
		finish_reveal()


func _show(t: float) -> void:
	_t = t
	for k in _mats.size():
		var on := clampf(t * 1.4 * _mats.size() - k, 0.0, 1.0)
		_mats[k].set_shader_parameter("gain", lerpf(GAIN_HIDDEN, GAIN_FOUND, on) * VARY[k % VARY.size()])
	queue_redraw()


func _draw() -> void:
	if _t <= 0.0:
		return
	var lines: Array = Zodiac.LIST[index].lines
	for k in lines.size():
		var u := clampf(_t * 1.4 * lines.size() - k, 0.0, 1.0)
		if u > 0.0:
			var a := Zodiac.star(index, lines[k][0]) * Zodiac.SCALE
			draw_line(a, a.lerp(Zodiac.star(index, lines[k][1]) * Zodiac.SCALE, u), Color(LINE, 0.42), 1.4, true)
	var g := clampf((_t - 0.72) / 0.28, 0.0, 1.0)
	if g > 0.0:
		Zodiac.draw_glyph(self, Zodiac.LIST[index].key, glyph_pos(), 12.0, Color(LINE, 0.9 * g), 1.8)


## 문양 자리 = 별자리 오른쪽 위. 맵 오른쪽 끝에 붙은 곳은 왼쪽 위.
func glyph_pos() -> Vector2:
	var st := get_parent()
	var right: float = st.world_bounds.end.x if st and st.get("world_bounds") != null else INF
	return Vector2(-74.0 if position.x + 96.0 > right else 74.0, -58.0)
