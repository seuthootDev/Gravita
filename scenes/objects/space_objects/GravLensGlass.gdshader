shader_type canvas_item;

// 중력 렌즈 유리(그림만): 안쪽 배경을 가운데로 갈수록 확대해 보이게 하고, 가장자리에 옅은 색 번짐.
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap;
uniform vec2 radii = vec2(130.0, 90.0);
uniform float strength = 0.38;

varying vec2 local_pos;

void vertex() {
	local_pos = VERTEX;
}

void fragment() {
	vec2 q = local_pos / radii;
	float r2 = clamp(dot(q, q), 0.0, 1.0);
	// 가운데 쪽 픽셀은 가운데에 더 가까운 배경을 읽는다 = 확대.
	vec2 pull = -local_pos * strength * (1.0 - r2);
	vec2 px = SCREEN_PIXEL_SIZE;
	float ca = 0.06 * r2;
	vec3 col;
	col.r = texture(screen_tex, SCREEN_UV + pull * (1.0 + ca) * px).r;
	col.g = texture(screen_tex, SCREEN_UV + pull * px).g;
	col.b = texture(screen_tex, SCREEN_UV + pull * (1.0 - ca) * px).b;
	col += vec3(0.03, 0.06, 0.09) * (1.0 - r2);
	COLOR = vec4(col, 1.0);
}
