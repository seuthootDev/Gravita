shader_type canvas_item;

// 선택 화면 스테이지 아이콘: 원 안에서 표면 무늬가 경도 방향으로 흘러 자전하는 행성.
// style 0 띠(가스), 1 점박이(암석), 2 구름(가스 구름), 3 블랙홀, 4 펄서, 5 자기장(세로 자기력선)
uniform vec4 c_base : source_color = vec4(0.23, 0.65, 0.63, 1.0);
uniform vec4 c_band : source_color = vec4(0.12, 0.37, 0.42, 1.0);
uniform vec4 c_rim : source_color = vec4(0.66, 0.70, 1.0, 1.0);
uniform int style = 0;
uniform float speed = 0.25;
uniform float alpha = 1.0;
uniform float seed = 0.0;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7)) + seed * 13.1) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	if (style == 2) {
		// 가스 구름: 원 경계 없이 부푸는 안개.
		float t = TIME * speed;
		float n = noise(p * 2.2 + vec2(t, 0.0)) * 0.6 + noise(p * 4.5 - vec2(t * 1.3, t * 0.4)) * 0.4;
		float m = smoothstep(1.0, 0.2, r + (n - 0.5) * 0.35) * (0.55 + 0.45 * sin(TIME * 1.5) * 0.15 + 0.4);
		COLOR = vec4(mix(c_band.rgb, c_base.rgb, n), clamp(m, 0.0, 1.0) * 0.9 * alpha);
	} else {
		float aa = fwidth(r) * 1.5;
		float disk = 1.0 - smoothstep(1.0 - aa, 1.0, r);
		float z = sqrt(max(0.0, 1.0 - r * r));
		float lon = atan(p.x, z) / 3.14159 + TIME * speed;
		float lat = p.y;
		vec3 col = c_base.rgb;
		if (style == 0) {
			float b = sin(lat * 13.0 + noise(vec2(lon * 3.0, lat * 4.0)) * 2.0);
			col = mix(c_base.rgb, c_band.rgb, smoothstep(0.2, 0.8, b));
		} else if (style == 1) {
			float s = noise(vec2(lon * 6.0, lat * 5.0));
			col = mix(c_base.rgb, c_band.rgb, smoothstep(0.55, 0.7, s));
		} else if (style == 3) {
			col = vec3(0.0);
		} else if (style == 4) {
			float beam = smoothstep(0.25, 0.0, abs(p.x)) * (0.5 + 0.5 * sin(TIME * 4.0));
			col = mix(c_base.rgb, vec3(1.0), beam * 0.6);
		} else if (style == 5) {
			float l = smoothstep(0.9, 1.0, abs(sin(lon * 3.14159 * 3.0)));
			col = mix(c_base.rgb, c_band.rgb, l * 0.85);
			col = mix(col, vec3(1.0, 0.42, 0.42), smoothstep(0.75, 0.95, -lat) * 0.6);
			col = mix(col, vec3(0.42, 0.66, 1.0), smoothstep(0.75, 0.95, lat) * 0.6);
		}
		// 왼쪽 위 빛 + 가장자리 어둡게 + 림 라이트.
		float lit = clamp(dot(normalize(vec3(p.x, p.y, z)), normalize(vec3(-0.5, -0.6, 0.8))), 0.0, 1.0);
		if (style != 3) {
			col *= 0.35 + 0.75 * lit;
		}
		float rim = smoothstep(0.78, 1.0, r) * disk;
		col = mix(col, c_rim.rgb, rim * (style == 3 ? 0.9 : 0.35));
		COLOR = vec4(col, disk * alpha);
	}
}
