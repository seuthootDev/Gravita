"""후보 해법 묶음을 엔진(헤드리스)으로 돌리는 도구(T132s). Try.gd/Try.tscn. 한 판 약 0.25초.
run(path, cands, max_frames) → [(win, star, reason, frames)]. cands = [{L, thrust, props?}] (props 값 [x, y] = Vector2).
탐색 예: plane.py(밀기 길이 × 다음 밀기 시작 지도), an.py(한 번 밀기 시작 × 길이 지도), sstar.py(별 위치 옮기며 길이 띠).
"""
import json, subprocess, sys, os
GODOT = os.environ.get("GODOT") or os.path.expanduser("~/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def run(path, cands, mx=3000, tag="a", timeout=280):
    fn = os.path.join(ROOT, "_tmp", f"try_{tag}.json")
    json.dump({"path": path, "max": mx, "cands": cands}, open(fn, "w"))
    p = subprocess.run([GODOT, "--headless", "--fixed-fps", "60", "--path", ROOT, "res://tools/robust/Try.tscn", "--", f"res://_tmp/try_{tag}.json"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    out = []
    for l in p.stdout.splitlines():
        if l.startswith("[TRY] ") and "DONE" not in l:
            _, i, w, s, why, fr = l.split()
            out.append((w == "W", s == "S", why, int(fr)))
    return out
def segs(t): return [[t[i], t[i+1]] for i in range(0, len(t), 2)]
def flat(s): return [x for p in s for x in p]
