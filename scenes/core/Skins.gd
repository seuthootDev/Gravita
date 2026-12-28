extends RefCounted

## 우주선 꾸미기 표(설계 docs/superpowers/specs/2026-12-28-rewards-zodiac-skins-design.md 4·5절). 전부 보기용 — 충돌·물리와 무관(펫 능력만 StageBase).
## 고른 값·열림 조건·저장 = GameState(skin·is_skin_open·set_skin). 리플레이 모드는 늘 기본 모습.
## name = 번역 키, need = [조건, 수]: stars = 별 수, signs = 황도 12궁 모두, rescues = 구조 12마리 모두. 첫 줄 = 기본.
## big = 꾸미기 화면 미리보기용 같은 그림(가져오기 배율만 큼).
const PARTS := ["hull", "flame", "aura", "pet"]
const PART_NAMES := {"hull": "UI_DRESS_HULL", "flame": "UI_DRESS_FLAME", "aura": "UI_DRESS_AURA", "pet": "UI_DRESS_PET"}
const DIR := "res://assets/svg/ship/"
const Rescues := preload("res://scenes/core/Rescues.gd")
const LIST := {
	"hull": [
		{"id": "", "name": "SKIN_DEFAULT", "file": "ship.svg", "need": []},
		{"id": "swallow", "name": "SKIN_HULL2", "file": "hull_swallow.svg", "need": ["stars", 60]},
		{"id": "manta", "name": "SKIN_HULL3", "file": "hull_manta.svg", "need": ["stars", 120]},
	],
	"flame": [
		{"id": "", "name": "SKIN_DEFAULT", "file": "flame.svg", "need": []},
		{"id": "blue", "name": "SKIN_BLUE", "file": "flame_blue.svg", "need": ["stars", 30]},
		{"id": "violet", "name": "SKIN_VIOLET", "file": "flame_violet.svg", "need": ["stars", 90]},
		{"id": "white", "name": "SKIN_WHITE", "file": "flame_white.svg", "need": ["stars", 150]},
	],
	"aura": [
		{"id": "", "name": "UI_OFF", "need": []},
		{"id": "on", "name": "UI_ON", "need": ["signs", 12]},
	],
	"pet": [
		{"id": "", "name": "UI_NONE", "need": []},
		{"id": "sprout", "name": "CREATURE_01", "need": ["rescues", 12], "color": Color("#4FE0C8")},
		{"id": "twins", "name": "CREATURE_02", "need": ["rescues", 12], "color": Color("#FF6F61")},
		{"id": "cyclops", "name": "CREATURE_03", "need": ["rescues", 12], "color": Color("#C8FF77")},
		{"id": "peepers", "name": "CREATURE_04", "need": ["rescues", 12], "color": Color("#C78CFF")},
		{"id": "foxtail", "name": "CREATURE_05", "need": ["rescues", 12], "color": Color("#FFB347")},
		{"id": "jelly", "name": "CREATURE_06", "need": ["rescues", 12], "color": Color("#7FD9FF")},
		{"id": "crystal", "name": "CREATURE_07", "need": ["rescues", 12], "color": Color("#F0E6FF")},
		{"id": "snail", "name": "CREATURE_08", "need": ["rescues", 12], "color": Color("#FFDCC2")},
		{"id": "moth", "name": "CREATURE_09", "need": ["rescues", 12], "color": Color("#5BE3A0")},
		{"id": "star", "name": "CREATURE_10", "need": ["rescues", 12], "color": Color("#FFE45E")},
		{"id": "spiky", "name": "CREATURE_11", "need": ["rescues", 12], "color": Color("#FF7A2E")},
		{"id": "longneck", "name": "CREATURE_12", "need": ["rescues", 12], "color": Color("#FF9FC0")},
	],
}
const AURA_FLAME := "flame_gold.svg"
## 성좌의 빛 세기(약함 0.6 · 보통 1.0 · 강함 1.5, 기본 = 보통). 몸체 금빛 물들이기도 이 값을 따른다.
const AURA_STRENGTH := 1.0
const GILD := "shader_type canvas_item;
uniform float amount = 0.75;
varying vec4 tint;
void vertex() {
	tint = COLOR;
}
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float l = dot(c.rgb, vec3(0.30, 0.55, 0.15));
	vec3 gold = mix(vec3(0.30, 0.17, 0.04), vec3(1.0, 0.80, 0.36), smoothstep(0.02, 0.62, l));
	gold = mix(gold, vec3(1.0, 0.97, 0.86), smoothstep(0.62, 1.0, l));
	COLOR = vec4(mix(c.rgb, gold, amount), c.a) * tint;
}"
static var _gild: Shader


static func find(part: String, id: String) -> Dictionary:
	for e: Dictionary in LIST[part]:
		if e.id == id:
			return e
	return {}


static func texture(file: String, big := false) -> Texture2D:
	return load(DIR + ("big/" if big else "") + file)


## 펫 그림: 큰 도감 그림을 작게 쓰므로 밉맵을 붙인다(없으면 거칠게 보인다). 쓰는 스프라이트는 PET_FILTER로.
const PET_FILTER := CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
static var _pets := {}


static func pet_texture(id: String) -> Texture2D:
	if not _pets.has(id):
		var img: Image = (load(Rescues.DIR + id + ".svg") as Texture2D).get_image()
		img.generate_mipmaps()
		_pets[id] = ImageTexture.create_from_image(img)
	return _pets[id]


static func _gild_material(strength: float) -> ShaderMaterial:
	if _gild == null:
		_gild = Shader.new()
		_gild.code = GILD
	var m := ShaderMaterial.new()
	m.shader = _gild
	m.set_shader_parameter("amount", minf(0.78 * strength, 1.0))
	return m


## 고른 몸체·불꽃·성좌의 빛을 선체·불꽃 스프라이트에 입힌다. sel = {hull, flame, aura}. 게임·크레딧·미리보기가 같이 쓴다.
## 성좌의 빛은 선체 스프라이트의 자식이라 숨김·렌즈 어긋남·둘째 상을 그대로 따라간다.
static func dress(hull: Sprite2D, flame: Sprite2D, sel: Dictionary, big := false, strength := AURA_STRENGTH) -> void:
	var on: bool = sel.get("aura", "") != ""
	hull.texture = texture(find("hull", sel.get("hull", "")).file, big)
	flame.texture = texture(AURA_FLAME if on else find("flame", sel.get("flame", "")).file, big)
	hull.material = _gild_material(strength) if on else null
	flame.material = null
	var aura := hull.get_node_or_null("ShipAura")
	if aura != null:
		hull.remove_child(aura)
		aura.queue_free()
	if on:
		aura = Node2D.new()
		aura.set_script(load("res://scenes/objects/ship/ShipAura.gd"))
		aura.name = "ShipAura"
		hull.add_child(aura)
		aura.setup(hull.texture, strength)
