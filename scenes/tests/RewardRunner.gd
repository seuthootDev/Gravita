extends Node

## 보상·황도 12궁·스킨·펫의 빠른 시험(설계 docs/superpowers/specs/2026-12-28-rewards-zodiac-skins-design.md).
## 실행(저장 파일을 지우므로 APPDATA를 따로 둔다): godot --headless --fixed-fps 60 --path . res://scenes/tests/RewardRunner.tscn [-- 묶음 이름...]
## 출력: [REWARD] PASS/FAIL …, 마지막 줄 [REWARD] DONE ok=<bool>.

var _ok := true


func _ready() -> void:
	get_tree().current_scene = null
	GameState.dev_unlock_all = false
	await get_tree().process_frame
	var only := OS.get_cmdline_user_args()
	for part in ["rescue"]:
		if only.is_empty() or part in only:
			GameState.replay_mode = false
			GameState.reset_progress()
			await call("_t_" + part)
	GameState.reset_progress()
	print("[REWARD] DONE ok=%s" % _ok)
	get_tree().quit(0 if _ok else 1)


func _check(what: String, ok: bool) -> void:
	_ok = _ok and ok
	print("[REWARD] %s %s" % ["PASS" if ok else "FAIL", what])


# --- 구조 보상 ---------------------------------------------------------------

func _t_rescue() -> void:
	var R := GameState.Rescues
	var sum := {}
	for r in R.LIST:
		sum[r.item] = int(sum.get(r.item, 0)) + R.ITEM_N
		sum[r.bonus] = int(sum.get(r.bonus, 0)) + R.BONUS_N
		_check("rescue %s gives two different items" % r.stage, r.item != r.bonus)
	_check("rescue totals %s" % sum, sum == {"gravity_invert": 6, "shield": 6, "gravity_off": 5, "fuel_boost": 6,
		"gravity_up": 5, "gravity_down": 4, "ability_off": 4})
	GameState.record_rescue("stage71")
	_check("stage71 first rescue: invert 2 + shield 1", GameState.item_count("gravity_invert") == 2 and GameState.item_count("shield") == 1)
	GameState.record_rescue("stage71")
	_check("stage71 again: nothing more", GameState.item_count("gravity_invert") == 2 and GameState.item_count("shield") == 1)
