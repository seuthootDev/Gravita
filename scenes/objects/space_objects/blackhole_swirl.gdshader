shader_type canvas_item;

// 블랙홀 강착 원반이 돈다(그림 전용, 사람 2026-12-08 "효과가 잘 안 보임" → 대비를 키움).
// 원반은 SVG에서 -18° 기운 타원(rx 118, ry 34). 줄기 밖은 어둡게, 줄기는 밝게 → 회전이 또렷이 보인다.
// 코어 둘레 광자 고리(r 40~50)는 반대 방향으로 반짝이고, 바깥 후광은 천천히 숨쉰다.
uniform float speed = 1.6;

void fragment() {
	vec4 col = texture(TEXTURE, UV);
	vec2 p = (UV - 0.5) * 256.0;
	float r = length(p);
	float a = radians(18.0);
	vec2 q = vec2(cos(a) * p.x - sin(a) * p.y, sin(a) * p.x + cos(a) * p.y);
	vec2 e = vec2(q.x / 118.0, q.y / 34.0);
	float el = length(e);
	float ang = atan(e.y, e.x);
	float ring = smoothstep(0.62, 0.78, el) * smoothstep(1.12, 0.96, el) * step(40.0, r);
	float s = 0.5 + 0.5 * sin(ang * 2.0 - TIME * speed);
	float streak = pow(s, 3.0);
	// 줄기 밖은 40%까지 어둡게, 줄기는 하얗게 달군다.
	col.rgb *= mix(1.0, 0.6 + 0.4 * streak, ring);
	col.rgb += vec3(1.0, 0.9, 1.0) * pow(s, 8.0) * ring * 0.9 * col.a;
	// 광자 고리: 코어 바로 바깥, 반대 방향 반짝임.
	float ph = smoothstep(38.0, 42.0, r) * smoothstep(52.0, 44.0, r);
	float pa = atan(p.y, p.x);
	col.rgb += vec3(0.85, 0.7, 1.0) * ph * (0.35 + 0.45 * pow(0.5 + 0.5 * sin(pa * 3.0 + TIME * 2.4), 4.0));
	col.a = max(col.a, ph * 0.6);
	// 바깥 후광 숨쉬기.
	float halo = smoothstep(66.0, 46.0, r) * step(40.0, r);
	col.a *= 1.0 + halo * 0.35 * sin(TIME * 1.3);
	COLOR = col * COLOR;
}
