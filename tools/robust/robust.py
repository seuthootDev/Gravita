"""조작 여유 폭 측정 드라이버(INBOX 2026-12-14 16:05). 엔진 = tools/robust/Robust.gd(헤드리스).

  python tools/robust/robust.py run [첫 id] [끝 번호]   측정(이어서). results.jsonl에 없는 단위만, 4개씩 병렬,
                                                    약 240초에 새 단위 시작을 멈춤(명령 하나 5분 규칙) → 다시 부르면 이어 감.
  python tools/robust/robust.py redo stage93         그 스테이지 결과를 지우고 다시(해법·배치를 바꾼 뒤).
  python tools/robust/robust.py table                docs/stages/robustness.md 목록 부분 + docs/robustness-table.md 전체 표를 다시 씀.
  python tools/robust/robust.py check stage93        한 스테이지 측정(redo) 후 6f 미만 조작을 출력, 있으면 종료 코드 1(마감 검사용).

기준(INBOX 16:05): 조작마다 "이기는 값이 연속 6프레임 이상인 자리"가 있어야 한다.
판정 폭 = max(adapt 띠, GRID의 같은 조작 최대 띠). adapt = 다음 밀기를 다시 맞춰 주는 띠(Robust.gd 머리말).
"""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
GODOT = os.environ.get("GODOT") or os.path.expanduser("~/Downloads/Godot_v4.7.2-stable_win64.exe/Godot_v4.7.2-stable_win64_console.exe")
RES = os.path.join(ROOT, "tools", "robust", "results.jsonl")
DOC = os.path.join(ROOT, "docs", "stages", "robustness.md")
FULL = os.path.join(ROOT, "docs", "robustness-table.md")
MAX_STAGE = 150
NEED = 6
BUDGET = 240
UNIT_TIMEOUT = 200


def godot(args, timeout):
    p = subprocess.run([GODOT, "--headless", "--fixed-fps", "60", "--path", ROOT,
                        "res://tools/robust/Robust.tscn", "--"] + args,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return p.stdout


def num(sid):
    return int(sid.replace("stage", ""))


def plan():
    units = []
    for line in godot(["plan"], 120).splitlines():
        if not line.startswith("[PLAN] "):
            continue
        sid, sol, layer, vars_, _ = line[7:].split(" ", 4)
        if num(sid) > MAX_STAGE:
            continue
        for v in vars_.split(","):
            units.append((sid, sol, layer, v))
    return units


def load():
    out = {}
    if os.path.exists(RES):
        for line in open(RES, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                out[(r["id"], r["sol"], r["layer"], r["var"])] = r
    return out


def save(rows):
    with open(RES, "w", encoding="utf-8") as f:
        for k in sorted(rows, key=lambda k: (num(k[0]), k[1], k[2], k[3])):
            f.write(json.dumps(rows[k], ensure_ascii=False) + "\n")


def one(u):
    try:
        for line in godot(list(u), UNIT_TIMEOUT).splitlines():
            if line.startswith("[ROBUST] "):
                return json.loads(line[9:])
    except subprocess.TimeoutExpired:
        return {"id": u[0], "sol": u[1], "layer": u[2], "var": u[3], "timeout": True}
    return None


def scan_units(rows):
    """6f 미만 조작마다 SCAN 단위(±20 훑기)."""
    out = []
    for (sid, sol), layers in summarize(rows).items():
        for ln, layer in layers.items():
            for v, (w, *_r) in judged(layer).items():
                if w is not None and w < NEED:
                    out.append((sid, sol, ln, "SCAN" + v))
    return out


def run(first=1, last=MAX_STAGE, only=None):
    rows = load()
    units = plan()
    todo = [u for u in units if first <= num(u[0]) <= last and (only is None or u[0] == only) and u not in rows]
    if not todo:  # 띠·격자가 다 있으면 6f 미만 조작의 넓은 훑기
        todo = [u for u in scan_units(rows) if first <= num(u[0]) <= last and (only is None or u[0] == only) and u not in rows]
    todo.sort(key=lambda u: u[3] == "GRID")  # 띠 먼저, 격자는 뒤
    t0 = time.time()
    done = 0
    with ThreadPoolExecutor(4) as ex:
        futs = {}
        while todo or futs:
            while todo and len(futs) < 4 and time.time() - t0 < BUDGET:
                u = todo.pop(0)
                futs[ex.submit(one, u)] = u
            if not futs:
                break
            fin, _ = wait(futs, return_when=FIRST_COMPLETED)
            for f in fin:
                u = futs.pop(f)
                r = f.result()
                if r is not None:
                    rows[u] = r
                    done += 1
            save(rows)
    print(f"done {done} units in {time.time() - t0:.0f}s, left {len(todo)}")
    return len(todo)


EMPTY = 99  # 길이를 늘려도 타지 않음(탱크가 빔) = "끝까지 누르기"라 맞출 필요 없음 → 통과로 센다


def width(r):
    """판정 폭(프레임)과 설명. 길이 조작이 위쪽에서 탱크가 비어 멈추면 끝까지 누르면 되므로 EMPTY(통과)."""
    if r.get("timeout"):
        return None, "시간 초과"
    if not r.get("base_win"):
        return 0, "저장 해법 실패"
    if r["var"].startswith("N") and r["adapt"]["why_hi"] == "empty":
        return EMPTY, ""
    return r["adapt"]["w"], ""


def summarize(rows):
    """스테이지·해법 → 층별 조작 폭 dict."""
    st = {}
    for k, r in rows.items():
        sid, sol, layer, v = k
        d = st.setdefault((sid, sol), {}).setdefault(layer, {"vars": {}, "segs": r.get("segs"), "L0": r.get("L0")})
        if v == "GRID":
            d["grid"] = r.get("grid") if r.get("base_win") else None
        elif v.startswith("SCAN"):
            d.setdefault("scan", {})[v[4:]] = r.get("scan", [])
        else:
            d["vars"][v] = r
    return st


def judged(layer):
    """조작마다 (판정 폭, fixed 폭, 근처 최대 폭, 이유)."""
    out = {}
    g = layer.get("grid") or {}
    last = len(layer["segs"] or []) - 1
    for v, r in layer["vars"].items():
        w, note = width(r)
        fx = r.get("fixed", {}).get("w") if r.get("base_win") else None
        near = w
        near_at = None
        if g and v in (f"N{last}", f"A{last}"):
            gb = g.get("best_N" if v.startswith("N") else "best_A", 0)
            if near is not None and gb > near:
                near = gb
        sc = layer.get("scan", {}).get(v)
        if sc is not None and near is not None:
            best = longest(sc)
            if best[0] > near:
                near = best[0]
                near_at = best[1]
        why = ""
        if r.get("base_win") and w is not None and w < NEED:
            a = r["adapt"]
            why = f"{a['lo']:+d}:{a['why_lo']} / {a['hi']:+d}:{a['why_hi']}"
        out[v] = (w, fx, near, why or note, near_at)
    return out


def longest(ds):
    """연속 d 목록에서 가장 긴 띠 (길이, 가운데 d)."""
    best, run, start = (0, 0), 0, None
    prev = None
    for d in sorted(ds):
        if prev is not None and d == prev + 1:
            run += 1
        else:
            run, start = 1, d
        if run > best[0]:
            best = (run, start + run // 2)
        prev = d
    return best


def fmt(w, cap=2 * 8 + 1):
    if w is None:
        return "?"
    if w == EMPTY:
        return "빈 탱크"
    return f"≥{w}" if w >= cap else str(w)


def table():
    rows = load()
    st = summarize(rows)
    below, lines = [], []
    for (sid, sol) in sorted(st, key=lambda k: (num(k[0]), k[1])):
        for ln, layer in sorted(st[(sid, sol)].items()):
            j = judged(layer)
            order = sorted(j, key=lambda v: (v != "L", v[1:], v[0]))
            cells = []
            for v in order:
                w, fx, near, why, near_at = j[v]
                mark = " ⚠" if (w is not None and w < NEED) else ""
                cells.append(f"{v} {fmt(w)}{'' if fx == w else f'(고정 {fmt(fx)})'}{mark}")
                if w is not None and w < NEED:
                    below.append((sid, sol, ln, v, w, near if near_at is None else f"{near} (d {near_at:+d})", why,
                                  "해법만" if (near or 0) >= NEED else "더 찾기·배치", tip(layer, v)))
            g = layer.get("grid")
            area = f"{g['area']}" if g else "?"
            lines.append(f"| {num(sid)} | {sol} | {ln} | {' · '.join(cells)} | {area} |")
    return below, lines


def tip(layer, v):
    """조작 한 줄 팁: 출발 뒤 몇 초에 / 몇 초 누름(60f = 1초)."""
    segs, L = layer["segs"] or [], layer["L0"]
    if v == "L":
        return f"준비 {L / 60:.2f}초에 출발"
    i = int(v[1:])
    a, b = segs[i]
    prev = L if i == 0 else segs[i - 1][1]
    if v[0] == "A":
        return f"{'출발' if i == 0 else '앞 밀기를 뗀'} 뒤 {(a - prev) / 60:.2f}초에 밀기 시작"
    return f"{(b - a) / 60:.2f}초({b - a}f) 누름"


def write_doc():
    below, lines = table()
    head = open(DOC, encoding="utf-8").read().split("<!-- TABLE -->")[0] if os.path.exists(DOC) else ""
    names = stage_names()
    out = [head.rstrip("\n"), "<!-- TABLE -->", "",
           "## 6f 미만 목록 (측정 자동 생성 — 사람 확인·팁 칸은 손으로)", "",
           "| 스테이지 | 해법 | 층 | 조작 | 폭 f | 근처 최대 f | 고치는 법 | 끊기는 까닭(아래/위) | 플레이 팁(저장 해법) |",
           "|---|---|---|---|---|---|---|---|---|"]
    for sid, sol, ln, v, w, near, why, fix, tp in below:
        out.append(f"| {num(sid)} {names.get(sid, '')} | {sol} | {ln} | {v} | {w} | {near if isinstance(near, str) else fmt(near)} | {fix} | {why} | {tp} |")
    stages = sorted({num(b[0]) for b in below})
    out.insert(out.index("## 6f 미만 목록 (측정 자동 생성 — 사람 확인·팁 칸은 손으로)") + 1,
               f"\n{len(below)}개 조작 · {len(stages)}개 스테이지: {', '.join(map(str, stages))}. "
               f"해법만 {sum(b[7] == '해법만' for b in below)} · 더 찾기·배치 {sum(b[7] != '해법만' for b in below)}.")
    out += ["", f"전체 표(1~{MAX_STAGE} 모든 조작): `docs/robustness-table.md`(C2 150줄 한도 때문에 따로)."]
    open(DOC, "w", encoding="utf-8").write("\n".join(out) + "\n")
    full = ["# 조작 여유 폭 전체 표 (자동 생성 — `python tools/robust/robust.py table`, 읽는 법 = docs/stages/robustness.md)", "",
            "조작별 판정 폭 f(60f = 1초, ⚠ = 6f 미만, `(고정 n)` = 다음 밀기를 다시 맞추지 않은 폭) · 2차원 = 마지막 밀기 (시작×길이) ±6 연결 WIN 칸 수(? = 시간 초과).", "",
            "| # | 해법 | 층 | 조작별 폭 | 2차원 |", "|---|---|---|---|---|"] + lines
    open(FULL, "w", encoding="utf-8").write("\n".join(full) + "\n")
    print(f"{len(below)} below {NEED}f")


def stage_names():
    import re
    src = open(os.path.join(ROOT, "scenes", "core", "GameState.gd"), encoding="utf-8").read()
    names = {m.group(1): m.group(2).split("— ")[-1] for m in re.finditer(r'\{"id": "(stage\d+)"[^}]*"name": "([^"]*)"', src)}
    import csv  # 91~는 이름이 번역 키(S0xx_NAME) → strings.csv 한국어 칸
    rows = csv.reader(open(os.path.join(ROOT, "assets", "i18n", "strings.csv"), encoding="utf-8"))
    head = next(rows)
    ko = head.index("ko")
    tr = {r[0]: r[ko] for r in rows if r}
    return {k: tr.get(v, v) for k, v in names.items()}


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "run":
        a = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        b = int(sys.argv[3]) if len(sys.argv) > 3 else MAX_STAGE
        sys.exit(0 if run(a, b) == 0 else 2)
    elif cmd in ("redo", "check"):
        sid = sys.argv[2]
        if cmd == "redo":  # 해법·배치를 바꿨으면 먼저 redo(지움 + 잼). 5분 안에 못 끝나면 check로 이어 감.
            save({k: v for k, v in load().items() if k[0] != sid})
        left = run(only=sid)
        if cmd == "check":
            st = summarize({k: v for k, v in load().items() if k[0] == sid})
            bad = [(sol, ln, v, w) for (s, sol), layers in st.items() for ln, layer in layers.items()
                   for v, (w, *_r) in judged(layer).items() if w is None or w < NEED]
            for b in bad:
                print("BELOW", sid, *b)
            if left:
                print("UNFINISHED", left, "units - call check again")
            sys.exit(1 if bad or left else 0)
    elif cmd == "table":
        write_doc()
