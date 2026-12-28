extends Node2D

## 성좌의 빛(황도 12궁 보상): 선체 윤곽을 따라 일렁이는 얇은 금빛 기운 + 가끔 흩어지는 별가루. 보기만(충돌·물리 없음).
## 선체 스프라이트의 자식. 보호막(원)과 헷갈리지 않게 선체 모양 그대로 따라간다. 단위 = 선체 그림 64×40.

const BOX := Vector2(96, 72)
const SHADER := "shader_type canvas_item;
render_mode blend_add, unshaded;
uniform sampler2D hull : filter_linear;
uniform vec4 gold : source_color = vec4(1.0, 0.80, 0.38, 1.0);
uniform float strength = 1.0;
varying vec4 tint;
const vec2 BOX = vec2(96.0, 72.0);
const vec2 HULL = vec2(64.0, 40.0);
void vertex() {
	tint = COLOR;
}
float body(vec2 p) {
	vec2 uv = p / HULL + 0.5;
	if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) {
		return 0.0;
	}
	return textureLod(hull, uv, 0.0).a;
}
void fragment() {
	vec2 p = (UV - 0.5) * BOX;
	float a = 0.0;
	for (int i = 0; i < 24; i++) {
		float t = float(i) * 0.2618;
		vec2 d = vec2(cos(t), sin(t));
		float wob = 1.0 + 0.22 * sin(TIME * 3.1 + t * 3.0 + p.x * 0.16);
		a += body(p - d * 2.2 * wob) * 0.5 + body(p - d * 4.6 * wob) * 0.32 + body(p - d * 7.4 * wob) * 0.18;
	}
	a = a / 24.0;
	float out_side = 1.0 - body(p);
	float breath = 0.78 + 0.22 * sin(TIME * 3.7);
	COLOR = vec4(gold.rgb * a * out_side * breath * 1.25 * strength * tint.rgb * tint.a, 1.0);
}"

static var _shader: Shader
static var _white: ImageTexture


func setup(hull: Texture2D, strength: float) -> void:
	# 선체 그림 배율(미리보기는 큰 그림)에 맞춰 64×40 단위로 쓴다.
	scale = hull.get_size() / Vector2(64, 40)
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SHADER
		var img := Image.create(1, 1, false, Image.FORMAT_RGBA8)
		img.fill(Color.WHITE)
		_white = ImageTexture.create_from_image(img)
	var glow := Sprite2D.new()
	glow.texture = _white
	glow.scale = BOX
	var m := ShaderMaterial.new()
	m.shader = _shader
	m.set_shader_parameter("hull", hull)
	m.set_shader_parameter("strength", strength)
	glow.material = m
	add_child(glow)
	var dust := CPUParticles2D.new()
	dust.local_coords = false
	dust.amount = maxi(2, roundi(4 * strength))
	dust.lifetime = 1.5
	dust.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	dust.emission_rect_extents = Vector2(26, 13)
	dust.gravity = Vector2.ZERO
	dust.direction = Vector2.LEFT
	dust.spread = 60.0
	dust.initial_velocity_min = 3.0
	dust.initial_velocity_max = 9.0
	dust.scale_amount_min = 1.2
	dust.scale_amount_max = 2.2
	var ramp := Gradient.new()
	ramp.set_color(0, Color(1.0, 0.92, 0.66, 0.9))
	ramp.set_color(1, Color(1.0, 0.80, 0.40, 0.0))
	dust.color_ramp = ramp
	add_child(dust)
