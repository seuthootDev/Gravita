class_name SpinPlanet
extends ColorRect

## 자전하는 행성 아이콘(선택 화면 스테이지 점, 홈 관측도). 종류 = GameState.STAGES의 "icon".
## 상태: speed(지금 고른 칸은 빠르게), dim(잠김 = 멈춤 + 흐림).

const SHADER := preload("res://scenes/ui/spin_planet.gdshader")
## 종류 -> [기본색, 무늬색, style]. 색은 docs/ASSETS.md 행성 그림 색을 따른다.
const KINDS := {
	"rocky": [Color("#3BA7A0"), Color("#1E5F6B"), 1],
	"gas": [Color("#E0A96D"), Color("#9C5B3B"), 0],
	"ice": [Color("#BFE9FF"), Color("#6FA8DC"), 0],
	"volcanic": [Color("#4A2420"), Color("#FF6A3D"), 1],
	"toxic": [Color("#9BE15D"), Color("#3F6B2A"), 0],
	"ringed": [Color("#8C7BFF"), Color("#5A4BC8"), 0],
	"frost": [Color("#DDF3FF"), Color("#8CC8F0"), 1],
	"blaze": [Color("#FFB547"), Color("#FF5E3A"), 0],
	"magnet": [Color("#2A3266"), Color("#FFF27A"), 5],
	"pulsar": [Color("#CFE3FF"), Color("#6AA8FF"), 4],
	"cloud": [Color("#B8A6D8"), Color("#6B5A8A"), 2],
	"blackhole": [Color("#000000"), Color("#000000"), 3],
	"sun": [Color("#FFD45C"), Color("#F07A28"), 1],
	"sprite": [Color("#E0425E"), Color("#6E0F26"), 0],
	"venus": [Color("#FFDDA0"), Color("#C3954F"), 0],
	"frb": [Color("#2A2160"), Color("#66FFD9"), 1],
	"jet_blue": [Color("#1A3A7A"), Color("#5CA8FF"), 1],
	"jet_giant": [Color("#3E1234"), Color("#FF4D9E"), 1],
	"jet_tgf": [Color("#323A50"), Color("#F4F6FF"), 1],
	"magnetar": [Color("#2A1E5C"), Color("#FF6AD5"), 5],
}

var kind := "rocky"


func _init(k := "rocky", px := 32.0, seed := 0.0) -> void:
	kind = k if KINDS.has(k) else "rocky"
	custom_minimum_size = Vector2(px, px)
	size = Vector2(px, px)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = SHADER
	var d: Array = KINDS[kind]
	m.set_shader_parameter("c_base", d[0])
	m.set_shader_parameter("c_band", d[1])
	m.set_shader_parameter("style", d[2])
	m.set_shader_parameter("c_rim", Color("#B57BFF") if kind == "blackhole" else (Color("#FFB347") if kind == "sun" else UiKit.C_PERI))
	m.set_shader_parameter("seed", seed)
	material = m
	set_spin(0.18)


func set_spin(v: float) -> void:
	(material as ShaderMaterial).set_shader_parameter("speed", v)


func set_alpha(a: float) -> void:
	(material as ShaderMaterial).set_shader_parameter("alpha", a)
