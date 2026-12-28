extends RefCounted

## 황도 12궁 표(설계 docs/superpowers/specs/2026-12-28-rewards-zodiac-skins-design.md 3절). 줄 순서 = 나오는 스테이지 순서.
## 자리(at)는 실제 게임으로 재서 정했다: 저장된 해법·평범한 시도로는 거의 안 지나고, 일부러 다르게 날리면 닿는다.
## 닿는 조작 예 = docs/tasks/zodiac-reach.json(시험 RewardRunner가 쓴다). at을 옮기면 다시 재야 한다.
## name = SIGN_<KEY>, 힌트(신화 한 줄) = MYTH_<KEY> 번역 키. stars = 별 자리(-1~1, × SCALE px), lines = 찾은 뒤 잇는 선.
const REACH := 40.0  # 우주선 중심이 이 거리 안이면 찾음
const SCALE := 62.0
const LIST: Array[Dictionary] = [
	{"key": "cancer", "stage": "stage9", "at": Vector2(660, 560),
		"stars": [[0, -.9], [0, -.2], [.1, .15], [-.7, .8], [.8, .7]], "lines": [[0, 1], [1, 2], [2, 3], [2, 4]]},
	{"key": "taurus", "stage": "stage17", "at": Vector2(620, 180),
		"stars": [[-1, -.7], [-.25, -.05], [0, .15], [.2, 0], [-.9, -.2], [.9, .5], [.5, .3]],
		"lines": [[0, 1], [1, 2], [2, 3], [4, 2], [3, 6], [6, 5]]},
	{"key": "leo", "stage": "stage31", "at": Vector2(740, 280),
		"stars": [[-1, .5], [-.55, -.1], [-.5, .45], [.4, .4], [.35, -.05], [.5, -.45], [.85, -.6], [1, -.35]],
		"lines": [[0, 1], [0, 2], [1, 2], [2, 3], [1, 4], [3, 4], [4, 5], [5, 6], [6, 7]]},
	{"key": "aquarius", "stage": "stage40", "at": Vector2(2340, 550),
		"stars": [[-1, -.2], [-.4, -.55], [0, -.35], [.3, -.6], [.2, 0], [.6, .4], [.4, .8], [-.3, .3]],
		"lines": [[0, 1], [1, 2], [2, 3], [2, 4], [4, 5], [5, 6], [2, 7]]},
	{"key": "libra", "stage": "stage52", "at": Vector2(1060, 260),
		"stars": [[0, -.8], [-.7, -.1], [.6, -.1], [-.6, .7], [.7, .7]], "lines": [[0, 1], [0, 2], [1, 2], [1, 3], [2, 4]]},
	{"key": "sagittarius", "stage": "stage63", "at": Vector2(1020, 420),
		"stars": [[-.5, -.2], [0, -.55], [.4, -.15], [.3, .45], [-.35, .5], [-.8, .2], [.9, .1]],
		"lines": [[0, 1], [1, 2], [2, 3], [3, 4], [4, 0], [0, 5], [5, 4], [2, 6], [3, 6]]},
	{"key": "scorpio", "stage": "stage79", "at": Vector2(1060, 230),
		"stars": [[.9, -.8], [1, -.4], [.8, -.1], [.45, -.35], [.2, 0], [0, .5], [-.4, .8], [-.8, .6], [-.7, .25]],
		"lines": [[0, 3], [1, 3], [2, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8]]},
	{"key": "virgo", "stage": "stage92", "at": Vector2(860, 420),
		"stars": [[-1, .1], [-.4, 0], [0, -.2], [.3, .15], [.2, .8], [-.1, -.8], [.7, -.35], [1, -.7]],
		"lines": [[0, 1], [1, 2], [2, 3], [3, 4], [2, 5], [3, 6], [6, 7]]},
	{"key": "capricorn", "stage": "stage102", "at": Vector2(700, 400),
		"stars": [[-1, -.4], [-.7, -.2], [0, .6], [.4, .5], [1, -.5], [.1, -.2]], "lines": [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5], [5, 0]]},
	{"key": "aries", "stage": "stage111", "at": Vector2(880, 680),
		"stars": [[-1, .25], [-.1, -.3], [.6, -.1], [.8, .2]], "lines": [[0, 1], [1, 2], [2, 3]]},
	{"key": "pisces", "stage": "stage122", "at": Vector2(520, 680),
		"stars": [[-.9, -.8], [-.6, -.6], [-.8, -.45], [-.3, .1], [0, .7], [.4, .4], [.8, .3], [1, .1], [1, .5]],
		"lines": [[0, 1], [1, 2], [2, 0], [1, 3], [3, 4], [4, 5], [5, 6], [6, 7], [7, 8], [8, 6]]},
	{"key": "gemini", "stage": "stage138", "at": Vector2(680, 700),
		"stars": [[-.4, -.9], [.2, -.9], [-.5, -.2], [.35, -.2], [-.8, .7], [-.3, .8], [.3, .8], [.8, .6]],
		"lines": [[0, 2], [1, 3], [2, 3], [2, 4], [2, 5], [3, 6], [3, 7]]},
]

## 문양(♈ 등)을 글꼴 없이 그리는 획: ["p", x, y, x, y, …] = 꺾은선, ["a", cx, cy, r, 시작°, 끝°] = 호. 상자 -1~1, y 아래.
const GLYPHS := {
	"aries": [["a", -.45, -.45, .45, 150, 360], ["p", 0, -.45, 0, .9], ["a", .45, -.45, .45, 180, 390]],
	"taurus": [["a", 0, .35, .55, 0, 360], ["a", 0, -.75, .55, 0, 180]],
	"gemini": [["a", 0, -1.6, .9, 45, 135], ["a", 0, 1.6, .9, 225, 315], ["p", -.35, -.75, -.35, .75], ["p", .35, -.75, .35, .75]],
	"cancer": [["a", -.5, -.2, .25, 0, 360], ["a", .5, .2, .25, 0, 360], ["a", 0, .4, 1.0, 217, 310], ["a", 0, -.4, 1.0, 37, 130]],
	"leo": [["a", -.5, .25, .28, 0, 360], ["p", -.33, .02, -.48, -.27], ["a", 0, -.4, .5, 165, 360], ["p", .5, -.4, .3, .55], ["a", .55, .6, .25, 180, 20]],
	"virgo": [["a", -.6, -.5, .22, 180, 360], ["a", -.16, -.5, .22, 180, 360], ["p", -.82, -.5, -.82, .6], ["p", -.38, -.5, -.38, .6],
		["p", .06, -.5, .06, .65, .25, .9], ["a", .34, -.1, .28, 180, 410], ["p", .52, .115, -.1, .85]],
	"libra": [["p", -.9, .7, .9, .7], ["p", -.9, .3, -.32, .3], ["a", 0, -.1, .51, 128, 412], ["p", .32, .3, .9, .3]],
	"scorpio": [["a", -.6, -.5, .22, 180, 360], ["a", -.16, -.5, .22, 180, 360], ["p", -.82, -.5, -.82, .6], ["p", -.38, -.5, -.38, .6],
		["p", .06, -.5, .06, .5], ["a", .36, .5, .3, 180, 70], ["p", .46, .78, .85, .35], ["p", .58, .38, .85, .35, .85, .62]],
	"sagittarius": [["p", -.8, .8, .8, -.8], ["p", .15, -.8, .8, -.8, .8, -.15], ["p", -.6, .0, .0, .6]],
	"capricorn": [["p", -.95, -.6, -.7, -.7, -.6, -.3, -.6, .45], ["a", -.3, -.3, .3, 180, 360], ["p", 0, -.3, 0, .55], ["a", .35, .3, .35, 180, 540], ["a", -.28, .55, .28, 0, 100]],
	"aquarius": [["p", -.9, -.1, -.55, -.5, -.2, -.1, .15, -.5, .5, -.1, .85, -.5], ["p", -.9, .5, -.55, .1, -.2, .5, .15, .1, .5, .5, .85, .1]],
	"pisces": [["a", -1.25, 0, .95, -62, 62], ["a", 1.25, 0, .95, 118, 242], ["p", -.6, 0, .6, 0]],
}


## 이 스테이지의 줄 번호. 표에 없으면 -1.
static func index_of(stage_id: String) -> int:
	for i in LIST.size():
		if LIST[i].stage == stage_id:
			return i
	return -1


static func name_key(i: int) -> String:
	return "SIGN_" + str(LIST[i].key).to_upper()


static func myth_key(i: int) -> String:
	return "MYTH_" + str(LIST[i].key).to_upper()


static func star(i: int, k: int) -> Vector2:
	return Vector2(LIST[i].stars[k][0], LIST[i].stars[k][1])


## 문양을 c(_draw 안)에 그린다. half = 상자 절반 크기(px).
static func draw_glyph(c: CanvasItem, key: String, center: Vector2, half: float, color: Color, width := 2.0) -> void:
	for s: Array in GLYPHS[key]:
		if s[0] == "a":
			c.draw_arc(center + Vector2(s[1], s[2]) * half, s[3] * half, deg_to_rad(s[4]), deg_to_rad(s[5]), 28, color, width, true)
		else:
			var pts := PackedVector2Array()
			for k in range(1, s.size(), 2):
				pts.append(center + Vector2(s[k], s[k + 1]) * half)
			c.draw_polyline(pts, color, width, true)


## 별과 선만(카드·수집품 화면용 정적 그림). 게임 속 모습은 objects/space_objects/ZodiacSpot.gd.
static func draw_figure(c: CanvasItem, i: int, center: Vector2, half: float, color: Color, with_lines := true) -> void:
	if with_lines:
		for l: Array in LIST[i].lines:
			c.draw_line(center + star(i, l[0]) * half, center + star(i, l[1]) * half, Color(color, color.a * 0.45), 1.5, true)
	for k in LIST[i].stars.size():
		c.draw_circle(center + star(i, k) * half, 5.0, Color(color, color.a * 0.18))
		c.draw_circle(center + star(i, k) * half, 2.6 if k % 3 == 0 else 2.0, color)
