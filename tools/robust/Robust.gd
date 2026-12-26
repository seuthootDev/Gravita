extends "res://scenes/tests/ReplayRunner.gd"

## 조작 여유 폭 측정(INBOX 2026-12-14 16:05). 저장된 해법을 지금 엔진에서 조작마다 ±프레임 흔들어
## "이 값을 품는 연속 WIN 띠"를 잰다. 실행·표: tools/robust/robust.py.
## 사용자 인자: `plan` = 모든 스테이지의 측정 단위 목록 / `<id> <sol> <layer> <var>` = 단위 하나 → `[ROBUST] {json}`.
##
## 층(layer): 테서랙트(81~90)는 tess(본 맵 1 + 방, tess_solution)와 main(본 맵 2), 그 밖은 main 하나.
## 조작(var):
##   L  = 출발 프레임 — 출발과 모든 추진을 함께 d만큼(출발 뒤 추진 타이밍은 그대로).
##   Ai = i번째 밀기 시작 — 그 밀기와 뒤 밀기를 함께 d만큼(길이 그대로). 출발과 같은 프레임이면 재지 않음
##        (스페이스를 누른 채 출발하면 정확히 맞음 = 타이밍 조작 아님).
##   Ni = i번째 밀기 길이 — 끝과 뒤 밀기를 d만큼. 늘린 칸이 실제로 타지 않으면(탱크 빔) 그 방향은 멈춤.
## 띠 두 가지:
##   fixed = 뒤 조작을 같은 상대 타이밍으로 둔 채(가장 엄격, adapt 실행에서 다시 맞추지 않고 이긴 만큼).
##   adapt = 각 d마다 다음 타이밍 조작(뒤의 첫 Aj, 출발 시작 밀기 제외)을 0, ±1 … ±ADAPT 안에서 다시 맞춰 WIN이 있으면 통과
##           (플레이어가 궤도를 보고 다음 밀기를 맞춤 — 93 수정 바퀴 기준). 다음 타이밍 조작이 없으면 fixed와 같다.
## SCAN<var> = 그 조작만 ±FAR 전부 훑어 이긴 d 목록(6f 미만 조작의 '근처 더 넓은 자리', robust.py scan).
## GRID = 마지막 밀기의 (시작 d, 길이 d) 격자를 원점에서 WIN 칸만 따라 ±GRID까지 넓힌 연결 영역(넓이·열/행 최대 띠).

const SPAN := 8
const ADAPT := 8
const GRID := 6
const FAR := 20

var _burned := {}  # 층 이름 → 실제로 탄 프레임 목록(층 안 frame)
var _base_frames := 0
var _prev_sum := 0


func _ready() -> void:
	GameState.replay_mode = true
	hold_frames = 0
	var a := OS.get_cmdline_user_args()
	if a.size() > 0 and a[0] == "plan":
		_plan()
	elif a.size() >= 4:
		await _unit(a[0], a[1], a[2], a[3])
	get_tree().quit()


func _sols(probe: Node) -> Dictionary:
	var r := {"base": {"L": int(probe.launch_frame), "segs": _segs(probe.solution_thrust)}}
	if not probe.star_solution_thrust.is_empty():
		r["star"] = {"L": int(probe.star_launch_frame), "segs": _segs(probe.star_solution_thrust)}
	return r


func _layers(probe: Node, kind: String, sols: Dictionary) -> Dictionary:
	var layers := {"main": sols[kind]}
	var tess: Dictionary = probe.tess_solution
	if not tess.is_empty() and kind == "base":
		layers["tess"] = {"L": int(tess.launch_frame), "segs": _segs(PackedInt32Array(tess.thrust))}
	return layers


func _plan() -> void:
	for entry in GameState.STAGES:
		var probe: Node = load(entry.path).instantiate()
		var sols := _sols(probe)
		for k in sols:
			var layers := _layers(probe, k, sols)
			for ln in layers:
				var s: Dictionary = layers[ln]
				var vars := ["L"]
				for i in s.segs.size():
					if s.segs[i][0] != s.L:
						vars.append("A%d" % i)
					vars.append("N%d" % i)
				vars.append("GRID")
				print("[PLAN] %s %s %s %s %s" % [entry.id, k, ln, ",".join(vars), JSON.stringify(s)])
		probe.free()


func _unit(id: String, kind: String, layer: String, v: String) -> void:
	var path: String = GameState.STAGES[GameState.stage_index(id)].path
	var probe: Node = load(path).instantiate()
	var sols := _sols(probe)
	var tess: Dictionary = probe.tess_solution
	var sol: Dictionary = _layers(probe, kind, sols)[layer]
	var need_star := kind == "star" or sols.size() == 1
	probe.free()
	var ctx := {"path": path, "layer": layer, "main": sols[kind], "tess": tess, "star": need_star}
	var out := {"id": id, "sol": kind, "layer": layer, "var": v, "segs": sol.segs, "L0": sol.L}
	var base := await _try(ctx, sol)
	out["base_win"] = _ok(base, need_star)
	out["frames"] = base.frames
	_base_frames = base.frames
	if out.base_win:
		if v == "GRID":
			out["grid"] = await _grid(ctx, sol)
		elif v.begins_with("SCAN"):
			out["scan"] = await _scan(ctx, sol, v.substr(4))
		else:
			var kc := v.substr(0, 1)
			var i := -1 if v == "L" else int(v.substr(1))
			var nxt := _next_timing(sol, i)
			out["adapt_var"] = ("A%d" % nxt) if nxt >= 0 else ""
			var bands := await _band(ctx, sol, kc, i, nxt)
			out["adapt"] = bands[0]
			out["fixed"] = bands[1]
	print("[ROBUST] " + JSON.stringify(out))


## i 뒤(L이면 처음부터)의 첫 타이밍 밀기(출발과 같은 프레임에 시작하는 밀기 제외).
func _next_timing(sol: Dictionary, i: int) -> int:
	for j in range(i + 1, sol.segs.size()):
		if sol.segs[j][0] != sol.L:
			return j
	return -1


func _segs(t: PackedInt32Array) -> Array:
	var r := []
	var i := 0
	while i + 1 < t.size():
		r.append([t[i], t[i + 1]])
		i += 2
	return r


func _ok(r: Dictionary, need_star: bool) -> bool:
	return r.win and (r.star or not need_star)


## 조작 하나를 d만큼(+ 길이 dn) 바꾼 층 해법. 잘못된 값이면 빈 Dictionary.
func _shift(sol: Dictionary, kind: String, i: int, d: int, dn := 0) -> Dictionary:
	var L: int = sol.L
	var segs := []
	for s in sol.segs:
		segs.append([s[0], s[1]])
	if kind == "L":
		L += d
		for s in segs:
			s[0] += d
			s[1] += d
		return {} if L < 0 else {"L": L, "segs": segs}
	var da := d if kind == "A" else 0
	var dl := d if kind == "N" else dn
	for j in range(i, segs.size()):
		segs[j][0] += da + (dl if j > i else 0)
		segs[j][1] += da + dl
	if segs[i][1] - segs[i][0] < 1:
		return {}
	var lo: int = L if i == 0 else segs[i - 1][1]
	if segs[i][0] < lo:
		return {}
	return {"L": L, "segs": segs}


func _flat(sol: Dictionary) -> Array:
	var t := []
	for s in sol.segs:
		t.append(s[0])
		t.append(s[1])
	return t


func _try(ctx: Dictionary, lsol: Dictionary) -> Dictionary:
	var test := {"thrust": _flat(ctx.main), "launch_frame": ctx.main.L}
	if not ctx.tess.is_empty():
		test["tess"] = ctx.tess
	if ctx.layer == "tess":
		test["tess"] = {"launch_frame": lsol.L, "thrust": _flat(lsol)}
	else:
		test.thrust = _flat(lsol)
		test.launch_frame = lsol.L
	max_frames = 7200 if _base_frames == 0 else _base_frames + 400
	# T156d: 테서랙트는 MAIN1·방 동안 stage.frame이 이어 세어짐(MAIN2에서 0) — 본 맵 1 비행이 길면(144: 코어 735f) 기본 MAIN2 frames + 400으로는 MAIN2 전에 TIMEOUT
	if _base_frames > 0 and not ctx.tess.is_empty():
		max_frames = maxi(max_frames, 1800)
	_burned = {}
	_prev_sum = 0
	var r := await _run(ctx.path, false, test)
	r["burned"] = _burned.get(ctx.layer, [])
	return r


## 밀기 i 안에서 실제로 탄 프레임 수.
func _seg_burn(r: Dictionary, s: Dictionary, i: int) -> int:
	var n := 0
	for f in r.burned:
		if f >= s.segs[i][0] and f < s.segs[i][1]:
			n += 1
	return n


## d만큼 바꾼 해법 s가 통과하는가. adapt >= 0이면 그 밀기 시작(뒤 밀기 함께)을 다시 맞춰 본다.
## 반환: [통과, 실패 이유, 밀기 i의 탄 프레임(N 늘리기 검사용), 다시 맞추지 않고(o = 0) 통과].
func _pass(ctx: Dictionary, s: Dictionary, i: int, adapt: int) -> Array:
	var offs := [0]
	if adapt >= 0:
		for k in range(1, ADAPT + 1):
			offs.append(k)
			offs.append(-k)
	var why := ""
	for o in offs:
		var t := s if o == 0 else _shift(s, "A", adapt, o)
		if t.is_empty():
			continue
		var r := await _try(ctx, t)
		if _ok(r, ctx.star):
			return [true, "", _seg_burn(r, t, i) if i >= 0 else 0, o == 0]
		if o == 0:
			why = r.reason if not r.win else "nostar"
	return [false, why, 0, false]


## 0을 품는 연속 띠(한쪽 최대 SPAN). 반환 [adapt 띠, fixed 띠] — fixed는 같은 실행에서 o = 0 통과가 이어진 만큼.
func _band(ctx: Dictionary, sol: Dictionary, kind: String, i: int, adapt: int) -> Array:
	var lim := {}
	var fx := {}
	var b0 := await _try(ctx, sol)
	var burn0 := _seg_burn(b0, sol, i) if i >= 0 else 0
	for dir in [1, -1]:
		var prev := burn0
		var got := 0
		var fgot := 0
		var fopen := true
		var why := "span"
		for step in range(1, SPAN + 1):
			var s := _shift(sol, kind, i, dir * step)
			if s.is_empty():
				why = "edge"
				break
			var p := await _pass(ctx, s, i, adapt)
			if not p[0]:
				why = p[1]
				break
			if kind == "N" and dir == 1 and p[2] <= prev:
				why = "empty"
				break
			prev = p[2]
			got = step
			if fopen and p[3]:
				fgot = step
			else:
				fopen = false
		lim["hi" if dir == 1 else "lo"] = got * dir
		lim["why_hi" if dir == 1 else "why_lo"] = why
		fx["hi" if dir == 1 else "lo"] = fgot * dir
	lim["w"] = lim.hi - lim.lo + 1
	fx["w"] = fx.hi - fx.lo + 1
	return [lim, fx]


## SCAN<var>: 그 조작 하나만 -FAR..+FAR 전부(뒤 밀기 함께 옮김, 다시 맞추지 않음) → 이긴 d 목록. 근처의 더 넓은 자리 찾기.
func _scan(ctx: Dictionary, sol: Dictionary, v: String) -> Array:
	var kc := v.substr(0, 1)
	var i := -1 if v == "L" else int(v.substr(1))
	var wins := []
	for d in range(-FAR, FAR + 1):
		var s := _shift(sol, kc, i, d)
		if s.is_empty():
			continue
		var r := await _try(ctx, s)
		if _ok(r, ctx.star):
			wins.append(d)
	return wins


## 마지막 밀기의 (시작 d, 길이 d) 격자: 원점에서 WIN 칸만 따라 넓힌다(4방향, ±GRID).
func _grid(ctx: Dictionary, sol: Dictionary) -> Dictionary:
	var i: int = sol.segs.size() - 1
	if i < 0:
		return {}
	var at_launch: bool = sol.segs[i][0] == sol.L
	var win := {}
	var seen := {Vector2i(0, 0): true}
	var q := [Vector2i(0, 0)]
	while not q.is_empty():
		var c: Vector2i = q.pop_back()
		if at_launch and c.x != 0:
			continue
		var s := _shift(sol, "A", i, c.x, c.y)
		if s.is_empty():
			continue
		var r := await _try(ctx, s)
		if not _ok(r, ctx.star):
			continue
		win[c] = true
		for dv in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = c + dv
			if absi(n.x) <= GRID and absi(n.y) <= GRID and not seen.has(n):
				seen[n] = true
				q.append(n)
	var best_n := [0, 0]
	var best_a := [0, 0]
	for x in range(-GRID, GRID + 1):
		var run := 0
		for y in range(-GRID, GRID + 1):
			run = run + 1 if win.has(Vector2i(x, y)) else 0
			if run > best_n[0]:
				best_n = [run, x]
	for y in range(-GRID, GRID + 1):
		var run := 0
		for x in range(-GRID, GRID + 1):
			run = run + 1 if win.has(Vector2i(x, y)) else 0
			if run > best_a[0]:
				best_a = [run, y]
	return {"seg": i, "area": win.size(), "best_N": best_n[0], "best_N_at_dA": best_n[1], "best_A": best_a[0], "best_A_at_dN": best_a[1], "at_launch": at_launch}


func _physics_process(_d: float) -> void:
	# 실제로 탄 프레임(탱크가 빈 뒤 누름은 빠짐)을 층별로 모은다. 마지막 구간 끝 - 1 = 방금 탄 프레임.
	var st: Node = null
	for c in get_children():
		if c.get("thrust_spans") != null:
			st = c
	if st == null:
		return
	var sum := 0
	for sp in st.thrust_spans:
		sum += sp.y - sp.x
	if sum != _prev_sum and sum > 0:
		var layer := "main" if st.tess_phase == st.Tess.MAIN2 else "tess"
		if not _burned.has(layer):
			_burned[layer] = []
		_burned[layer].append(st.thrust_spans[-1].y - 1)
	_prev_sum = sum
