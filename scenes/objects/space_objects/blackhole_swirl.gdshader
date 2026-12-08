shader_type canvas_item;

// 블랙홀 강착 원반에 빛 줄기가 돈다(그림 전용, 사람 2026-12-08). 원반은 SVG에서 -18° 기운 타원(rx 118, ry 34).
uniform float speed = 1.1;
uniform float amount = 0.55;

void fragment() {
	vec4 col = texture(TEXTURE, UV);
	vec2 p = (UV - 0.5) * 256.0;
	float a = radians(18.0);
	vec2 q = vec2(cos(a) * p.x - sin(a) * p.y, sin(a) * p.x + cos(a) * p.y);
	// 타원을 원으로 펴서 원반 위 각도.
	vec2 e = vec2(q.x / 118.0, q.y / 34.0);
	float ang = atan(e.y, e.x);
	float ring = smoothstep(0.55, 0.75, length(e)) * smoothstep(1.15, 0.95, length(e));
	float core = step(40.0, length(p));
	float streak = pow(0.5 + 0.5 * sin(ang * 3.0 - TIME * speed), 6.0);
	col.rgb += vec3(0.95, 0.85, 1.0) * streak * ring * core * amount * col.a;
	COLOR = col * COLOR;
}
