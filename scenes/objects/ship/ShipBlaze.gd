extends Node2D

## 흰 불꽃(별 150개): 하얗게 달아오른 심에서 뒤로 갈수록 파랗게 타들어 가는, 혜성 꼬리처럼 길게 일렁이는 불꽃 + 불티. 보기만.
## 불꽃 스프라이트의 자식이라 켜짐·깜빡임·크기를 그대로 따른다(원래 그림은 dress가 숨김). 단위 = 불꽃 그림 48×24, 뿌리 = 오른쪽 끝.

const BOX := Vector2(120, 48)
const CENTER := Vector2(-34, 0)
const SHADER := "shader_type canvas_item;
render_mode blend_add, unshaded;
const vec2 BOX = vec2(120.0, 48.0);
uniform vec3 deep = vec3(0.02, 0.10, 0.62);
uniform vec3 edge = vec3(0.10, 0.38, 1.0);
uniform vec3 warm = vec3(0.52, 0.82, 1.0);
varying vec4 tint;
void vertex() {
	tint = COLOR;
}
float perm(float x) {
	return mod((34.0 * x + 1.0) * x, 289.0);
}
// 정수만 쓰는 난수: 칸 경계에서 값이 어긋나지 않는다(sin 방식은 네모난 경계가 보였다).
float hash(vec2 p) {
	return perm(perm(mod(p.x, 289.0)) + mod(p.y, 289.0)) / 289.0;
}
float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
void fragment() {
	vec2 p = (UV - vec2(0.0, 0.5)) * BOX;
	float u = 1.0 - p.x / BOX.x;
	float t = mod(TIME, 600.0);
	float flow = p.x * 0.075 + t * 5.5;
	float n = noise(vec2(flow, p.y * 0.16)) * 0.65 + noise(vec2(flow * 2.1, p.y * 0.34 + 7.0)) * 0.35;
	float y = p.y + sin(p.x * 0.11 + t * 9.0) * 4.0 * u * u + (n - 0.5) * 11.0 * u;
	float w = 9.0 * smoothstep(-0.02, 0.10, u) * pow(max(1.0 - u, 0.0), 0.75) + 0.01;
	float d = 1.0 - abs(y) / w;
	float burn = d - (n - 0.32) * 1.35 * smoothstep(0.12, 1.0, u);
	float body = smoothstep(0.0, 0.42, burn);
	float heat = clamp(burn * 1.10 + 0.20 - u * 0.95, 0.0, 1.0);
	vec3 c = mix(deep, edge, smoothstep(0.0, 0.28, heat));
	c = mix(c, warm, smoothstep(0.24, 0.50, heat));
	c = mix(c, vec3(1.0, 0.98, 0.96), smoothstep(0.42, 0.72, heat));
	COLOR = vec4(c * body * (1.0 - smoothstep(0.80, 1.0, u)) * tint.rgb * tint.a, 1.0);
}"

static var _shader: Shader
static var _white: ImageTexture


func setup(px: float) -> void:
	scale = Vector2.ONE * px  # 미리보기는 큰 그림이라 그 배율만큼
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SHADER
		var img := Image.create(1, 1, false, Image.FORMAT_RGBA8)
		img.fill(Color.WHITE)
		_white = ImageTexture.create_from_image(img)
	var f := Sprite2D.new()
	f.texture = _white
	f.scale = BOX
	f.position = CENTER
	var m := ShaderMaterial.new()
	m.shader = _shader
	f.material = m
	add_child(f)
	var e := CPUParticles2D.new()
	e.local_coords = false
	e.amount = 7
	e.lifetime = 0.55
	e.position = Vector2(-20, 0)
	e.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	e.emission_rect_extents = Vector2(26, 4)
	e.gravity = Vector2.ZERO
	e.spread = 180.0
	e.initial_velocity_min = 6.0
	e.initial_velocity_max = 20.0
	e.scale_amount_min = 1.0
	e.scale_amount_max = 2.0
	var ramp := Gradient.new()
	ramp.set_color(0, Color(0.52, 0.82, 1.0, 1.0))
	ramp.set_color(1, Color(0.10, 0.38, 1.0, 0.0))
	e.color_ramp = ramp
	add_child(e)
