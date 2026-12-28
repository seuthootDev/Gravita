extends RefCounted

## 구조 도감 표(INBOX 2026-12-21 10:55): 구조 캡슐 안 생명체 12마리. 줄 순서 = 도감 순서.
## 캡슐 그림(RescueCapsule)·도감(ui/RescueBook)·클리어 패널(HUD)·보상(GameState.record_rescue)이 모두 이 표를 읽는다.
## name = 번역 키, stage = 구조 칸 id("" = 아직 칸 없음 → 도감에서 실루엣), item·bonus = 그 칸을 **처음** 구조할 때 받는 아이템(ITEM_N개·BONUS_N개).
## 새 칸에 캡슐을 넣으면 빈 줄의 stage만 채운다(checks.sh C21: 캡슐 있는 씬 = 이 표, 모두 Stage 140 이하).
## 사람 2026-12-28: 연료·보호막만이 아니라 일곱 아이템을 모두 섞는다(칸마다 다른 두 종류, 모두 3개). 표 = 설계 2026-12-28-rewards-zodiac-skins.
## 인벤토리에 들어갈 뿐, 걸지 않으면 판에 영향 없음.
const ITEM_N := 2
const BONUS_N := 1
const DIR := "res://assets/svg/creatures/"
const LIST: Array[Dictionary] = [
	{"name": "CREATURE_01", "tex": "sprout", "stage": "stage71", "item": "gravity_invert", "bonus": "shield"},
	{"name": "CREATURE_02", "tex": "twins", "stage": "stage73", "item": "gravity_off", "bonus": "fuel_boost"},
	{"name": "CREATURE_03", "tex": "cyclops", "stage": "stage75", "item": "gravity_up", "bonus": "gravity_down"},
	{"name": "CREATURE_04", "tex": "peepers", "stage": "stage80", "item": "shield", "bonus": "ability_off"},
	{"name": "CREATURE_05", "tex": "foxtail", "stage": "stage83", "item": "ability_off", "bonus": "gravity_invert"},
	{"name": "CREATURE_06", "tex": "jelly", "stage": "stage88", "item": "fuel_boost", "bonus": "gravity_off"},
	{"name": "CREATURE_07", "tex": "crystal", "stage": "stage96", "item": "gravity_down", "bonus": "shield"},
	{"name": "CREATURE_08", "tex": "snail", "stage": "stage103", "item": "gravity_up", "bonus": "ability_off"},
	{"name": "CREATURE_09", "tex": "moth", "stage": "stage112", "item": "gravity_invert", "bonus": "fuel_boost"},
	{"name": "CREATURE_10", "tex": "star", "stage": "stage121", "item": "shield", "bonus": "gravity_up"},
	{"name": "CREATURE_11", "tex": "spiky", "stage": "stage128", "item": "gravity_off", "bonus": "gravity_down"},
	{"name": "CREATURE_12", "tex": "longneck", "stage": "stage138", "item": "fuel_boost", "bonus": "gravity_invert"},
]


## 이 스테이지의 줄 번호. 표에 없으면 -1.
static func index_of(stage_id: String) -> int:
	for i in LIST.size():
		if stage_id != "" and LIST[i].stage == stage_id:
			return i
	return -1


static func texture(i: int) -> Texture2D:
	return load(DIR + LIST[i].tex + ".svg")
