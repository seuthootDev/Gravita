shader_type canvas_item;

uniform vec4 bg_a : source_color = vec4(0.02, 0.03, 0.06, 1.0);
uniform vec4 bg_b : source_color = vec4(0.00, 0.00, 0.00, 1.0);
uniform vec4 star_color : source_color = vec4(0.70, 0.85, 1.0, 1.0);

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

float star_layer(vec2 uv, float density, float twinkle_speed) {
	vec2 gv = uv * density;
	vec2 id = floor(gv);
	vec2 f = fract(gv);
	float h = hash(id);
	vec2 p = vec2(hash(id + 1.23), hash(id + 4.56));
	float d = length(f - p);
	float s = smoothstep(0.035, 0.0, d);
	float t = 0.65 + 0.35 * sin(TIME * twinkle_speed + h * 6.2831);
	return s * step(0.965, h) * t;
}

// 밝은 별(사람 2026-12-08 "별이 잘 안 보임 → 진한 별도"): 드물게, 크게 + 빛 번짐 + 십자 빛살, 색 섞기, 천천히 반짝.
// 화면 비율(16:9)을 맞춰 동그랗게. 아주 천천히 흐른다.
float bright_star(vec2 uv, float density, out vec3 tint) {
	vec2 gv = uv * density;
	vec2 id = floor(gv);
	vec2 f = fract(gv);
	float h = hash(id + 7.77);
	tint = vec3(1.0);
	if (h < 0.86) {
		return 0.0;
	}
	vec2 p = 0.25 + 0.5 * vec2(hash(id + 2.1), hash(id + 8.4));
	vec2 d = f - p;   // 셀 단위(1셀 ≈ 72px)
	float r = length(d);
	float core = smoothstep(0.032, 0.008, r);
	float glow = exp(-r * 16.0) * 0.38;
	float spike = (exp(-abs(d.x) * 140.0) * exp(-abs(d.y) * 14.0) + exp(-abs(d.y) * 140.0) * exp(-abs(d.x) * 14.0)) * 0.6;
	float tw = 0.70 + 0.30 * sin(TIME * (0.6 + h) + h * 40.0);
	float k = hash(id + 3.3);
	tint = k < 0.55 ? vec3(1.0, 0.98, 0.95) : (k < 0.8 ? vec3(0.66, 0.70, 1.0) : vec3(0.94, 0.75, 0.63));
	return (core * 1.2 + glow + spike) * tw * mix(0.55, 1.0, hash(id + 5.5));
}

void fragment() {
	vec2 uv = UV;

	// Subtle vertical gradient.
	vec4 col = mix(bg_b, bg_a, smoothstep(0.0, 1.0, uv.y));

	// Stars (3 layers).
	float s1 = star_layer(uv + vec2(0.01 * TIME, 0.0), 70.0, 1.2);
	float s2 = star_layer(uv + vec2(-0.015 * TIME, 0.02 * TIME), 120.0, 1.6);
	float s3 = star_layer(uv + vec2(0.02 * TIME, -0.01 * TIME), 200.0, 2.1);
	float stars = s1 + 0.7 * s2 + 0.45 * s3;
	col.rgb += star_color.rgb * stars;
	vec2 auv = vec2(uv.x * 16.0 / 9.0, uv.y) + vec2(0.004 * TIME, 0.0);
	vec3 bt;
	float b = bright_star(auv, 9.0, bt);
	col.rgb += bt * b;

	// Slight vignette.
	vec2 v = uv - 0.5;
	float vig = smoothstep(0.85, 0.25, dot(v, v));
	col.rgb *= vig;

	COLOR = col;
}

