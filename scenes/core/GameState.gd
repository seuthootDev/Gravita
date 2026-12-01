extends Node

## 전역 진행 상태와 씬 전환. 오토로드 이름: GameState.
## 모든 씬 전환은 여기를 거친다(loop/checks.sh C7).

const SAVE_PATH := "user://progress.cfg"
const MENU_SCENE := "res://scenes/startScreen/StartScreen.tscn"

## 스테이지 목록. 순서 = 해금 순서. T4~T8에서 항목을 추가한다.
const STAGES: Array[Dictionary] = [
	{"id": "stage1", "name": "Stage 1 — 첫 궤도", "path": "res://scenes/stages/stage1/Stage1.tscn"},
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
	_cfg.load(SAVE_PATH)  # 없으면 빈 상태로 시작한다.


# --- 조회 ---------------------------------------------------------------

func stage_index(id: String) -> int:
	for i in STAGES.size():
		if STAGES[i].id == id:
			return i
	return -1


func is_unlocked(id: String) -> bool:
	var i := stage_index(id)
	if i == 0:
		return true
	if i < 0:
		return false
	return get_stars(STAGES[i - 1].id) > 0


func get_stars(id: String) -> int:
	return int(_cfg.get_value(id, "stars", 0))


func get_best_fuel(id: String) -> float:
	return float(_cfg.get_value(id, "best_fuel", 0.0))


func has_next_stage(id: String) -> bool:
	var i := stage_index(id)
	return i >= 0 and i + 1 < STAGES.size()


func fail_text(reason: String) -> String:
	return FAIL_TEXT.get(reason, reason)


# --- 기록 ---------------------------------------------------------------

func record_clear(id: String, stars: int, fuel_ratio: float) -> void:
	if replay_mode or stage_index(id) < 0:
		return
	_cfg.set_value(id, "stars", maxi(stars, get_stars(id)))
	_cfg.set_value(id, "best_fuel", maxf(fuel_ratio, get_best_fuel(id)))
	_cfg.save(SAVE_PATH)


# --- 씬 전환 ------------------------------------------------------------

func goto_menu() -> void:
	current_stage_id = ""
	get_tree().change_scene_to_file(MENU_SCENE)


## T3에서 스테이지 선택 화면이 생기기 전까지는 메뉴로 간다.
func goto_stage_select() -> void:
	goto_menu()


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
