class_name BodyClass
extends RefCounted

## 천체 크기 등급 = 고정 물리 (PLAN 게임 규칙, T15b). 물리 값과 중력장 링 색의 유일한 출처.
## 스테이지는 등급만 고른다. 값을 덮어쓰지 않는다(loop/checks.sh C10).
## 최대 가속 = strength / min_dist². 링 색: 약함 흰색 → 파랑 → 남색 → 보라(블랙홀).

enum Size { SMALL, MEDIUM, LARGE }

## 관대한 충돌(T15c): 위험 판정은 그림이 확실히 겹칠 때만. 천체 충돌 반경 = 그림 반경 × HITBOX_SCALE.
const HITBOX_SCALE := 0.85
## 우주선 선체(위험물이 보는 몸) = 캡슐(사람 결정 2026-12-03). 축 = 앞코-꼬리(우주선 회전을 따라감).
## 선체 그림(0.6배)은 x -13.8~17.4, y ±5.7 → 살짝 작게: 반지름 5, 전체 길이 28, 중심 x +1.5(앞코 쪽).
const SHIP_HULL_RADIUS := 5.0
const SHIP_HULL_LENGTH := 28.0
const SHIP_HULL_OFFSET_X := 1.5
## 우주선 Reach(Goal·별·웜홀이 보는 Area, 층 비트 4) 반경. 유리한 판정이라 줄이지 않는다(T15c 전 몸 반경과 같다).
const SHIP_REACH_RADIUS := 18.0
const REACH_LAYER := 4

# body: 충돌·시각 반경, radius: 영향권, strength, min_dist, color/width: 링
const PLANET := {
	Size.SMALL: {"body": 40.0, "radius": 200.0, "strength": 2_700_000.0, "min_dist": 60.0,
		"color": Color(0.55, 0.85, 1.0, 0.85), "width": 2.0},
	Size.MEDIUM: {"body": 50.0, "radius": 240.0, "strength": 6_750_000.0, "min_dist": 60.0,
		"color": Color(0.33, 0.55, 1.0, 0.92), "width": 2.5},
	Size.LARGE: {"body": 62.0, "radius": 280.0, "strength": 13_500_000.0, "min_dist": 60.0,
		"color": Color(0.4, 0.42, 1.0, 0.98), "width": 3.0},
}

const MOON := {
	Size.SMALL: {"body": 10.0, "radius": 90.0, "strength": 400_000.0, "min_dist": 40.0,
		"color": Color(0.9, 0.92, 0.96, 0.45), "width": 1.5},
	Size.MEDIUM: {"body": 14.0, "radius": 110.0, "strength": 700_000.0, "min_dist": 40.0,
		"color": Color(0.93, 0.95, 1.0, 0.65), "width": 1.75},
	Size.LARGE: {"body": 18.0, "radius": 130.0, "strength": 1_100_000.0, "min_dist": 40.0,
		"color": Color(1.0, 1.0, 1.0, 0.85), "width": 2.0},
}

const BLACK_HOLE := {"body": 24.0, "radius": 300.0, "strength": 18_000_000.0, "min_dist": 40.0,
	"color": Color(0.82, 0.45, 1.0, 0.92), "width": 3.0}

## 단원 2 오브젝트(T23). 펄서는 한 종류(등급처럼 고정). 세기는 Medium과 Large 행성 사이, 링 색도 그 사이.
## 켜짐·꺼짐 길이와 위상만 스테이지가 정한다(Pulsar.gd export).
const PULSAR := {"body": 18.0, "radius": 260.0, "strength": 9_000_000.0, "min_dist": 60.0,
	"color": Color(0.36, 0.5, 1.0, 0.95), "width": 2.75}
## 반사판: 판 반두께(접촉 = 선체 반지름 + 이 값), 반사 뒤 속도 배율.
const REFLECTOR_HALF_THICK := 4.0
const REFLECTOR_DAMP := 0.9
## 충전 정거장: 판정 반경(우주선 Reach와 더함), 채우는 양 = 지급량 × 비율(상한 지급량), 한 판 한 번.
const CHARGER_RADIUS := 20.0
const CHARGER_RATIO := 0.3


static func hitbox(body_radius: float) -> float:
	return body_radius * HITBOX_SCALE


static func planet(size: int) -> Dictionary:
	return PLANET[size]


static func moon(size: int) -> Dictionary:
	return MOON[size]


## 중력장 링(GravityViz)에 등급 값을 넣는다.
static func apply_viz(viz: Node, spec: Dictionary) -> void:
	if viz == null:
		return
	viz.set("radius", spec["radius"])
	viz.set("dash_color", spec["color"])
	viz.set("width", spec["width"])
	if viz is CanvasItem:
		(viz as CanvasItem).queue_redraw()
