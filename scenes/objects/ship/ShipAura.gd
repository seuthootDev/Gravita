extends Node2D

## 성좌의 빛(황도 12궁 보상): 선체 윤곽을 따라 일렁이는 혜성 꼬리처럼 뒤로 끌리는 은백색 오라 + 가끔 흩어지는 별가루. 보기만(충돌·물리 없음).
## 외계 친구(펫)도 같은 빛을 두른다(setup_pet, 사람 2026-12-28): 꼬리가 짧고 우주선이 가는 반대쪽으로 흐른다(set_heading).
## 선체 스프라이트의 자식. 보호막(원)과 헷갈리지 않게 선체 모양 그대로 따라간다. 단위 = 선체 그림 64×40.

const BOX := Vector2(200, 88)
const SHIFT := Vector2(-54, 0)  # 꼬리 쪽으로 넓힌 그림 상자의 중심
const TAIL := 112.0
const PET_BOX := Vector2(168, 168)
const PET_TAIL := 62.0
const SHADER := "shader_type canvas_item;
render_mode blend_add, unshaded;
uniform sampler2D hull : filter_linear_mipmap;
uniform float lod = 0.0;
uniform vec4 silver : source_color = vec4(0.80, 0.88, 1.0, 1.0);
uniform float strength = 1.0;
uniform vec2 BOX = vec2(200.0, 88.0);
uniform vec2 SHIFT = vec2(-54.0, 0.0);
uniform vec2 HULL = vec2(64.0, 40.0);
uniform float TAIL = 112.0;
uniform vec2 dir = vec2(1.0, 0.0);
uniform float flame_gap = 1.0;
varying vec4 tint;
void vertex() {
	tint = COLOR;
}
float body(vec2 p) {
	vec2 uv = p / HULL + 0.5;
	if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) {
		return 0.0;
	}
	return textureLod(hull, uv, lod).a;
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
	vec2 p = (UV - 0.5) * BOX + SHIFT;
	// 머리: 선체 둘레의 얇은 빛.
	float rim = 0.0;
	for (int i = 0; i < 16; i++) {
		float t = float(i) * 0.3927;
		vec2 d = vec2(cos(t), sin(t));
		rim += body(p - d * 1.8) * 0.5 + body(p - d * 4.2) * 0.3 + body(p - d * 7.0) * 0.2;
	}
	rim /= 16.0;
	// 꼬리: 선체를 뒤로 끌며 옅어지고 가늘어진다. 뒤로 갈수록 연기처럼 흔들린다.
	float t2 = mod(TIME, 600.0);
	vec2 side = vec2(-dir.y, dir.x);
	vec2 q = vec2(dot(p, dir), dot(p, side));  // x = 가는 쪽, y = 옆
	float n = noise(vec2(q.x * 0.045 + t2 * 2.6, q.y * 0.13)) * 0.6 + noise(vec2(q.x * 0.10 + t2 * 4.4, q.y * 0.24 + 9.0)) * 0.4;
	float tail = 0.0;
	for (int i = 1; i <= 30; i++) {
		float k = (float(i) - 0.5) / 30.0;
		float y = q.y * (1.0 + 0.75 * k) + (n - 0.5) * 15.0 * k + sin(t2 * 3.4 - k * 5.0) * 2.2 * k;
		float soft = 1.5 + 4.0 * k;
		vec2 at = dir * (q.x + k * TAIL) + side * y;
		tail += (body(at - side * soft) + body(at) + body(at + side * soft)) / 3.0 * pow(1.0 - k, 1.2);
	}
	tail /= 30.0;
	float back = clamp((4.0 - q.x) / TAIL, 0.0, 1.0);
	tail *= mix(1.0, 0.45 + 1.05 * n, smoothstep(0.0, 0.35, back)) * (1.0 - smoothstep(0.75, 1.05, back));
	// 불꽃이 지나는 가운데는 비워 불꽃 색을 지킨다(은빛이 불꽃을 감싼다).
	tail *= mix(1.0, smoothstep(1.0, 10.0, abs(p.y)) * 0.75 + 0.25, smoothstep(0.10, 0.28, back) * flame_gap);
	float out_side = 1.0 - body(p);
	float breath = 0.84 + 0.16 * sin(TIME * 3.7);
	float a = (rim * 1.1 + tail * 2.3) * out_side * breath;
	vec3 c = mix(silver.rgb, vec3(1.0), smoothstep(0.2, 0.7, a));
	COLOR = vec4(c * a * strength * tint.rgb * tint.a, 1.0);
}"

static var _shader: Shader
static var _white: ImageTexture

var _mat: ShaderMaterial
var _dust: CPUParticles2D


func setup(hull: Texture2D, strength: float) -> void:
	# 선체 그림 배율(미리보기는 큰 그림)에 맞춰 64×40 단위로 쓴다.
	scale = hull.get_size() / Vector2(64, 40)
	_build(hull, strength, BOX, SHIFT)


## 펫 그림: 높이를 40으로 본다(게임에서 24px = 우주선과 같은 배율이라 빛 두께도 같다).
func setup_pet(art: Texture2D, strength: float) -> void:
	scale = Vector2.ONE * (art.get_size().y / 40.0)
	_build(art, strength, PET_BOX, Vector2.ZERO)
	_mat.set_shader_parameter("HULL", Vector2(40.0 * art.get_size().aspect(), 40.0))
	_mat.set_shader_parameter("TAIL", PET_TAIL)
	_mat.set_shader_parameter("lod", maxf(0.0, log(art.get_size().y / 32.0) / log(2.0)))  # 큰 그림을 작게 그리므로 줄인 그림을 읽는다
	_mat.set_shader_parameter("flame_gap", 0.0)
	_dust.amount = 2
	_dust.emission_rect_extents = Vector2(14, 14)
	set_heading(0.0)


## 꼬리는 angle(펫 그림 기준 라디안) 반대쪽으로 흐른다.
func set_heading(angle: float) -> void:
	var d := Vector2.from_angle(angle)
	_mat.set_shader_parameter("dir", d)
	_dust.position = d * -26.0
	_dust.direction = -d


func _build(hull: Texture2D, strength: float, box: Vector2, shift: Vector2) -> void:
	if _shader == null:
		_shader = Shader.new()
		_shader.code = SHADER
		var img := Image.create(1, 1, false, Image.FORMAT_RGBA8)
		img.fill(Color.WHITE)
		_white = ImageTexture.create_from_image(img)
	var glow := Sprite2D.new()
	glow.texture = _white
	glow.scale = box
	glow.position = shift
	var m := ShaderMaterial.new()
	m.shader = _shader
	m.set_shader_parameter("hull", hull)
	m.set_shader_parameter("strength", strength)
	m.set_shader_parameter("BOX", box)
	m.set_shader_parameter("SHIFT", shift)
	m.set_shader_parameter("TAIL", TAIL)
	_mat = m
	glow.material = m
	add_child(glow)
	var dust := CPUParticles2D.new()
	dust.local_coords = false
	dust.amount = maxi(2, roundi(4 * strength))
	dust.lifetime = 1.5
	dust.emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	dust.position = Vector2(-30, 0)
	dust.emission_rect_extents = Vector2(34, 11)
	dust.gravity = Vector2.ZERO
	dust.direction = Vector2.LEFT
	dust.spread = 60.0
	dust.initial_velocity_min = 3.0
	dust.initial_velocity_max = 9.0
	dust.scale_amount_min = 1.2
	dust.scale_amount_max = 2.2
	var ramp := Gradient.new()
	ramp.set_color(0, Color(1.0, 1.0, 1.0, 0.9))
	ramp.set_color(1, Color(0.80, 0.88, 1.0, 0.0))
	dust.color_ramp = ramp
	_dust = dust
	add_child(dust)
