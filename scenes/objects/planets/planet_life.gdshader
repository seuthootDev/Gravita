shader_type canvas_item;

// 행성 자전 표현(그림 전용, 물리 무관 — 사람 2026-12-08 "자전하거나 조금씩 움직이면").
// 원본 SVG는 그대로 두고, 몸체 원 안에 구 표면을 따라 도는 구름·얼룩 층을 얹는다(3D 노이즈라 이음매 없음).
uniform vec2 c_uv = vec2(0.5);          // 몸체 중심(텍스처 UV)
uniform vec2 r_uv = vec2(0.4375);       // 몸체 반경(텍스처 UV, x·y 따로 — 고리 행성은 가로가 넓다)
uniform float speed = 0.10;             // 자전 rad/s
uniform float cloud_amt = 0.22;         // 밝은 구름 세기
uniform float shade_amt = 0.16;         // 어두운 얼룩 세기
uniform vec3 tint : source_color = vec3(1.0);
uniform float seed = 0.0;
uniform float tilt = 0.35;              // 자전축 기울기(rad)
uniform float scale = 2.6;              // 무늬 크기

float hash(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float noise(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x),
			mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x),
			mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

float fbm(vec3 p) {
	float v = 0.0;
	float a = 0.5;
	for (int i = 0; i < 4; i++) {
		v += a * noise(p);
		p = p * 2.03 + vec3(1.7, 9.2, 3.1);
		a *= 0.5;
	}
	return v;
}

void fragment() {
	vec4 col = texture(TEXTURE, UV);
	vec2 d = (UV - c_uv) / r_uv;
	float rr = dot(d, d);
	if (rr < 1.0 && col.a > 0.5) {
		vec3 n = vec3(d.x, d.y, sqrt(1.0 - rr));
		// 축 기울기 → 자전.
		float ct = cos(tilt), st = sin(tilt);
		vec3 p = vec3(ct * n.x - st * n.y, st * n.x + ct * n.y, n.z);
		float a = TIME * speed + seed * 6.28;
		float ca = cos(a), sa = sin(a);
		p = vec3(ca * p.x + sa * p.z, p.y, -sa * p.x + ca * p.z);
		// 위도 방향으로 살짝 늘린 띠 느낌.
		float v = fbm(vec3(p.x, p.y * 1.6, p.z) * scale + seed * 13.0);
		float cloud = smoothstep(0.55, 0.78, v);
		float shade = smoothstep(0.42, 0.30, v);
		float limb = smoothstep(1.0, 0.70, rr);          // 가장자리로 갈수록 옅게
		float lit = clamp(0.35 + 0.65 * dot(n, normalize(vec3(-0.45, -0.55, 0.7))), 0.0, 1.0);
		col.rgb = mix(col.rgb, tint, cloud * cloud_amt * limb * lit);
		col.rgb *= 1.0 - shade * shade_amt * limb;
	}
	COLOR = col * COLOR;
}
