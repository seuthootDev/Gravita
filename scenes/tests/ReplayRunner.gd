extends Node

## GameState.STAGES의 모든 스테이지를 리플레이 모드로 실행해 해법을 검증한다.
## 스테이지마다: 해법 리플레이 2회(결정성) + 무추진 1회(방치하면 실패해야 함).
## 출력: [REPLAY] <id> WIN frames=<n> fuel_left=<0.00> star=<bool> | [REPLAY] <id> FAIL(<reason>) frames=<n>
## 마지막 줄: [REPLAY] DONE all_win= deterministic= idle_fails= all_star=(해법 리플레이가 모든 스테이지에서 별을 먹었는가)
## 실행: project_run(mode="custom", scene="res://scenes/tests/ReplayRunner.tscn") 후 logs_read(source="game").

## 이 프레임 수를 넘기면 FAIL(TIMEOUT).
@export var max_frames := 7200
## 결과가 난 뒤 오버레이를 보여주는 시간(물리 프레임). 화면 확인용.
@export var hold_frames := 45
## 비어 있지 않으면 이 id의 스테이지만 돌린다(스크린샷용 임시 씬에서 쓴다).
@export var only_stage := ""

var _all_win := true
var _deterministic := true
var _idle_fails := true
var _all_star := true


func _ready() -> void:
	GameState.replay_mode = true
	for entry in GameState.STAGES:
		var id: String = entry.id
		if only_stage != "" and id != only_stage:
			continue
		var a := await _run(entry.path, false)
		print(_fmt(id, a))
		var b := await _run(entry.path, false)
		print(_fmt(id, b))
		var idle := await _run(entry.path, true)
		print("[REPLAY] %s IDLE %s" % [id, _fmt(id, idle).trim_prefix("[REPLAY] %s " % id)])
		_all_win = _all_win and a.win and b.win
		_deterministic = _deterministic and a.frames == b.frames and a.win == b.win
		_idle_fails = _idle_fails and not idle.win
		_all_star = _all_star and a.star and b.star
	print("[REPLAY] DONE all_win=%s deterministic=%s idle_fails=%s all_star=%s" % [_all_win, _deterministic, _idle_fails, _all_star])
	GameState.replay_mode = false


func _fmt(id: String, r: Dictionary) -> String:
	if r.win:
		return "[REPLAY] %s WIN frames=%d fuel_left=%.2f star=%s" % [id, r.frames, r.fuel, r.star]
	return "[REPLAY] %s FAIL(%s) frames=%d" % [id, r.reason, r.frames]


func _run(path: String, idle: bool) -> Dictionary:
	var stage: Node = load(path).instantiate()
	if idle:
		stage.solution_thrust = PackedInt32Array()
	var result := {"win": false, "reason": "TIMEOUT", "frames": 0, "fuel": 0.0, "star": false}
	var done := [false]
	stage.stage_cleared.connect(func(star: bool, fuel: float) -> void:
		result.win = true
		result.star = star
		result.fuel = fuel
		result.frames = stage.frame
		done[0] = true)
	stage.stage_failed.connect(func(reason: String) -> void:
		result.reason = reason
		result.frames = stage.frame
		done[0] = true)
	add_child(stage)
	while not done[0] and stage.frame < max_frames:
		await get_tree().physics_frame
	if not done[0]:
		result.frames = stage.frame
	for i in hold_frames:
		await get_tree().physics_frame
	stage.queue_free()
	await get_tree().process_frame
	return result
