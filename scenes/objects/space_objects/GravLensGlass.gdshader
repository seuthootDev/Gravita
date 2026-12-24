shader_type canvas_item;

// 중력 렌즈 유리(그림만): 렌즈 뒤 배경(별)을 점 렌즈처럼 휘게 보인다.
// 고리 반지름(einstein) 근처 별은 고리를 따라 늘어난 호가 되고, 안쪽은 뒤집힌 상이 보인다.
// 가장자리로 갈수록 휨이 0이 되어 렌즈 밖 배경과 이음매가 없다. 우주선·천체는 렌즈 위에 그려져 휘지 않는다.
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform vec2 radii = vec2(130.0, 90.0);
uniform float einstein = 0.62;
// 월드 px → 화면 px 배율(카메라 줌).
uniform float px_scale = 1.0;
// 소용돌이(아인슈타인 링 강화판, 2026-12-24): 원천 자리를 (swirl + spin)·fade만큼 돌린다. 0이면 원본 렌즈 그대로.
uniform float swirl = 0.0;
uniform float spin = 0.0;

// 렌즈 뒤 먼 별(렌즈 자리 기준, 결정적). 휨이 눈에 보이게 하는 재료 — 배경 별만으로는 렌즈 안이 비어 보인다.
uniform float star_cell = 20.0;
uniform float star_density = 0.4;

varying vec2 local_pos;

vec2 hash2(vec2 p) {
	p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
	return fract(sin(p) * 43758.5453);
}

float far_stars(vec2 p) {
	float acc = 0.0;
	vec2 c0 = floor(p / star_cell);
	for (int j = -1; j <= 1; j++) {
		for (int i = -1; i <= 1; i++) {
			vec2 c = c0 + vec2(float(i), float(j));
			vec2 h = hash2(c);
			if (h.x > star_density) { continue; }
			vec2 centre = (c + hash2(c + 17.0)) * star_cell;
			float d = length(p - centre);
			float b = 0.35 + 0.65 * fract(h.y * 7.0);
			acc += b * smoothstep(2.4, 0.0, d);
		}
	}
	return acc;
}

void vertex() {
	local_pos = VERTEX;
}

void fragment() {
	vec2 q = local_pos / radii;
	float r = max(length(q), 1e-3);
	float fade = pow(clamp(1.0 - r * r, 0.0, 1.0), 2.0);
	// 점 렌즈: 보이는 자리 θ의 빛은 원래 θ − E²/θ 에서 온다(가장자리에서 보정 0).
	float beta = r - einstein * einstein / r * fade;
	beta = clamp(beta, -1.6, 1.6);
	vec2 src = q / r * beta * radii;
	float ang = (swirl + spin) * fade;
	src = mat2(vec2(cos(ang), sin(ang)), vec2(-sin(ang), cos(ang))) * src;
	vec2 disp = (src - local_pos) * px_scale;
	vec2 px = SCREEN_PIXEL_SIZE;
	float ca = 0.04 * fade;
	vec3 col;
	col.r = textureLod(screen_tex, SCREEN_UV + disp * (1.0 + ca) * px, 0.0).r;
	col.g = textureLod(screen_tex, SCREEN_UV + disp * px, 0.0).g;
	col.b = textureLod(screen_tex, SCREEN_UV + disp * (1.0 - ca) * px, 0.0).b;
	col += vec3(0.02, 0.04, 0.07) * fade;
	// 먼 별: 같은 휨으로 읽는다(고리 근처는 호로 늘어남). 가장자리로 갈수록 옅게 해서 이음매를 없앤다.
	float edge = smoothstep(1.0, 0.8, r);
	col += vec3(0.85, 0.92, 1.0) * far_stars(src) * 1.1 * edge;
	COLOR = vec4(col, 1.0);
}
