class_name PlanetLife
extends RefCounted

## 행성 그림에 생기를 준다(물리 무관): 자전 셰이더(planet_life.gdshader) + 스프라이트만 1~2px 둥실.
## PlanetGravity._ready(게임 중에만)가 부른다. 충돌·중력 중심은 노드 위치 그대로라 리플레이·판정에 영향 없다.

const SHADER := preload("res://scenes/objects/planets/planet_life.gdshader")
## 텍스처 파일 이름 → [구름 색, 자전 속도, 구름 세기, 얼룩 세기, 무늬 크기]
const KINDS := {
	"rocky": [Color(0.95, 0.92, 0.85), 0.07, 0.16, 0.20, 3.2],
	"rocky_collapse": [Color(1.0, 0.62, 0.3), 0.06, 0.12, 0.14, 3.2],
	"gas": [Color(1.0, 0.95, 0.85), 0.14, 0.26, 0.14, 2.0],
	"ice": [Color(1, 1, 1), 0.08, 0.30, 0.10, 2.6],
	"volcanic": [Color(1.0, 0.55, 0.25), 0.06, 0.18, 0.22, 3.0],
	"toxic": [Color(0.85, 1.0, 0.6), 0.10, 0.24, 0.14, 2.4],
	"ringed": [Color(0.95, 0.92, 1.0), 0.12, 0.22, 0.12, 2.0],
	"frost": [Color(1, 1, 1), 0.07, 0.28, 0.10, 2.8],
	"blaze": [Color(1.0, 0.85, 0.45), 0.11, 0.26, 0.18, 2.6],
	"magnet": [Color(0.85, 0.9, 1.0), 0.09, 0.20, 0.14, 2.4],
}
const BODY_PX := 112.0
const FLOAT_PX := 1.5


static func apply(sprite: Sprite2D, seed: float) -> void:
	if sprite == null or sprite.texture == null:
		return
	var kind := sprite.texture.resource_path.get_file().get_basename()
	var spec: Array = KINDS.get(kind, KINDS["rocky"])
	var ts := sprite.texture.get_size()
	# SVG는 몸체 중심이 그림 가운데, 반경 112(가로 384 고리 행성도 같음, docs/ASSETS.md). 임포트 배율이 달라도 비율은 같다.
	var k := ts.y / 256.0
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("c_uv", Vector2(0.5, 0.5))
	mat.set_shader_parameter("r_uv", Vector2(BODY_PX * k / ts.x, BODY_PX * k / ts.y))
	mat.set_shader_parameter("tint", spec[0])
	mat.set_shader_parameter("speed", spec[1])
	mat.set_shader_parameter("cloud_amt", spec[2])
	mat.set_shader_parameter("shade_amt", spec[3])
	mat.set_shader_parameter("scale", spec[4])
	mat.set_shader_parameter("seed", fmod(seed, 1.0))
	mat.set_shader_parameter("tilt", lerpf(-0.45, 0.45, fmod(seed * 7.13, 1.0)))
	sprite.material = mat
	# 둥실: 스프라이트만 천천히 위아래(행성마다 위상 다르게). 트윈은 그림 프레임 기준 — 물리 프레임과 무관.
	var base := sprite.position
	var tw := sprite.create_tween().set_loops().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	var per := 2.6 + fmod(seed * 3.7, 1.4)
	sprite.position = base + Vector2(0, -FLOAT_PX * (1.0 if fmod(seed * 5.0, 1.0) > 0.5 else -1.0))
	tw.tween_property(sprite, "position", base + Vector2(0, FLOAT_PX), per)
	tw.tween_property(sprite, "position", base + Vector2(0, -FLOAT_PX), per)
