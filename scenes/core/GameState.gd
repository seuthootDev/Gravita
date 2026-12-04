extends Node

## 전역 진행 상태와 씬 전환. 오토로드 이름: GameState.
## 모든 씬 전환은 여기를 거친다(loop/checks.sh C7).

const SAVE_PATH := "user://progress.cfg"
const MENU_SCENE := "res://scenes/startScreen/StartScreen.tscn"
const SELECT_SCENE := "res://scenes/ui/StageSelect.tscn"
const ENDING_SCENE := "res://scenes/ui/Ending.tscn"

## 스테이지 선택 화면의 칸 수와 칸 이름. 칸 i의 id는 slot_id(i) = "stage<i+1>".
## STAGES에 아직 없는 칸은 선택 화면에서 "준비 중"으로 보인다. 마지막 칸을 클리어하면 엔딩.
## 이름이 빈 칸은 아직 설계 전이다(Stage 6~10은 T14~T18에서 채운다).
const SLOT_COUNT := 10
const SLOT_NAMES: Array[String] = ["첫 궤도", "달의 춤", "연쇄 스윙바이", "사건의 지평선", "웜홀 릴레이", "반환점", "달맞이", "나눠 쓰기", "소행성 호위", "마지막 도약"]

## 스테이지 목록. 순서 = 해금 순서. T4~T8에서 항목을 추가한다.
const STAGES: Array[Dictionary] = [
	{"id": "stage1", "name": "Stage 1 — 첫 궤도", "path": "res://scenes/stages/stage1/Stage1.tscn"},
	{"id": "stage2", "name": "Stage 2 — 달의 춤", "path": "res://scenes/stages/stage2/Stage2.tscn"},
	{"id": "stage3", "name": "Stage 3 — 연쇄 스윙바이", "path": "res://scenes/stages/stage3/Stage3.tscn"},
	{"id": "stage4", "name": "Stage 4 — 사건의 지평선", "path": "res://scenes/stages/stage4/Stage4.tscn"},
	{"id": "stage5", "name": "Stage 5 — 웜홀 릴레이", "path": "res://scenes/stages/stage5/Stage5.tscn"},
	{"id": "stage6", "name": "Stage 6 — 반환점", "path": "res://scenes/stages/stage6/Stage6.tscn"},
	{"id": "stage7", "name": "Stage 7 — 달맞이", "path": "res://scenes/stages/stage7/Stage7.tscn"},
	{"id": "stage8", "name": "Stage 8 — 나눠 쓰기", "path": "res://scenes/stages/stage8/Stage8.tscn"},
	{"id": "stage9", "name": "Stage 9 — 소행성 호위", "path": "res://scenes/stages/stage9/Stage9.tscn"},
	{"id": "stage10", "name": "Stage 10 — 마지막 도약", "path": "res://scenes/stages/stage10/Stage10.tscn"},
]

## 실패 사유 코드 → HUD 문구 (docs/ARCHITECTURE.md 표와 같아야 한다).
const FAIL_TEXT := {
	"PLANET_COLLISION": "행성에 충돌했습니다",
	"MOON_COLLISION": "위성에 충돌했습니다",
	"HAZARD": "장애물에 부딪혔습니다",
	"BLACK_HOLE": "블랙홀에 빨려 들어갔습니다",
	"MAP_OUT": "우주 미아가 되었습니다",
}

## ReplayRunner가 켠다. 켜져 있으면 저장하지 않고 키 입력을 무시한다.
var replay_mode := false
var current_stage_id := ""

var _cfg := ConfigFile.new()


func _ready() -> void:
	load_progress()


## 디스크에서 진행도를 읽는다(없으면 빈 상태). 1차 형식(`stars` 1~3)은 `cleared = stars > 0`, `star = false`로 옮긴다.
func load_progress() -> void:
	_cfg = ConfigFile.new()
	_cfg.load(SAVE_PATH)
	var migrated := false
	for id in _cfg.get_sections():
		if _cfg.has_section_key(id, "stars"):
			var old := int(_cfg.get_value(id, "stars", 0))
			_cfg.set_value(id, "cleared", is_cleared(id) or old > 0)
			_cfg.set_value(id, "star", has_star(id))
			_cfg.erase_section_key(id, "stars")
			migrated = true
	if migrated:
		_cfg.save(SAVE_PATH)


# --- 조회 ---------------------------------------------------------------

func stage_index(id: String) -> int:
	for i in STAGES.size():
		if STAGES[i].id == id:
			return i
	return -1


func slot_id(i: int) -> String:
	return "stage%d" % (i + 1)


## 칸 i가 열렸는가: 첫 칸이거나 앞 칸을 클리어했다. (스테이지가 만들어졌는지와 무관)
func is_slot_unlocked(i: int) -> bool:
	return i == 0 or is_cleared(slot_id(i - 1))


func is_final_stage(id: String) -> bool:
	return id == slot_id(SLOT_COUNT - 1)


## 별을 얻은 칸 수 (칸마다 최대 1개).
func total_stars() -> int:
	var n := 0
	for i in SLOT_COUNT:
		if has_star(slot_id(i)):
			n += 1
	return n


func is_unlocked(id: String) -> bool:
	var i := stage_index(id)
	if i == 0:
		return true
	if i < 0:
		return false
	return is_cleared(STAGES[i - 1].id)


func is_cleared(id: String) -> bool:
	return bool(_cfg.get_value(id, "cleared", false))


func has_star(id: String) -> bool:
	return bool(_cfg.get_value(id, "star", false))


func get_best_fuel(id: String) -> float:
	return float(_cfg.get_value(id, "best_fuel", 0.0))


func has_next_stage(id: String) -> bool:
	var i := stage_index(id)
	return i >= 0 and i + 1 < STAGES.size()


func fail_text(reason: String) -> String:
	return FAIL_TEXT.get(reason, reason)


# --- 기록 ---------------------------------------------------------------

## 클리어 기록. 별과 최고 남은 연료는 한 번 얻으면 유지된다.
func record_clear(id: String, star: bool, fuel_ratio: float) -> void:
	if replay_mode or stage_index(id) < 0:
		return
	_cfg.set_value(id, "cleared", true)
	_cfg.set_value(id, "star", star or has_star(id))
	_cfg.set_value(id, "best_fuel", maxf(fuel_ratio, get_best_fuel(id)))
	_cfg.save(SAVE_PATH)


## 진행도 초기화. 테스트(FlowRunner)용.
func reset_progress() -> void:
	_cfg = ConfigFile.new()
	_cfg.save(SAVE_PATH)


# --- 씬 전환 ------------------------------------------------------------

func goto_menu() -> void:
	current_stage_id = ""
	get_tree().change_scene_to_file(MENU_SCENE)


func goto_stage_select() -> void:
	current_stage_id = ""
	get_tree().change_scene_to_file(SELECT_SCENE)


func goto_ending() -> void:
	current_stage_id = ""
	get_tree().change_scene_to_file(ENDING_SCENE)


func goto_stage(id: String) -> void:
	var i := stage_index(id)
	if i < 0:
		push_error("GameState: 알 수 없는 스테이지 id: %s" % id)
		return
	current_stage_id = id
	get_tree().change_scene_to_file(STAGES[i].path)


func goto_next_stage() -> void:
	if has_next_stage(current_stage_id):
		goto_stage(STAGES[stage_index(current_stage_id) + 1].id)
	else:
		goto_stage_select()


func restart_stage() -> void:
	get_tree().reload_current_scene()
