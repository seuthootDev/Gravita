"""Gravita 플레이 기록 표 (T38).

진행도 파일(Godot ConfigFile, user://progress.cfg)의 스테이지별 기록을 표로 찍는다.
  python tools/playstats.py [progress.cfg 경로]
경로를 안 주면 Windows 기본 위치 %APPDATA%/Godot/app_userdata/Gravita/progress.cfg.
"!"  = 머문 시간 또는 출발 횟수가 기록 있는 스테이지 평균의 1.5배 이상(오래 걸린 스테이지).
"""
import os
import re
import sys

LONG = 1.5


def default_path():
    return os.path.join(os.environ.get("APPDATA", ""), "Godot", "app_userdata", "Gravita", "progress.cfg")


def parse_cfg(text):
    """[section] 아래 key=value 줄만 읽는다(값은 bool/숫자/문자열)."""
    data, sec = {}, None
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(";"):
            continue
        m = re.fullmatch(r"\[(.+)\]", line)
        if m:
            sec = data.setdefault(m.group(1), {})
            continue
        if sec is None or "=" not in line:
            continue
        k, v = (s.strip() for s in line.split("=", 1))
        if v in ("true", "false"):
            sec[k] = v == "true"
        else:
            try:
                sec[k] = float(v)
            except ValueError:
                sec[k] = v.strip('"')
    return data


def fmt_time(s):
    s = int(round(s))
    return "%d:%02d" % (s // 60, s % 60)


def stage_num(name, galaxy="milkyway"):
    """섹션 이름 → 칸 번호. T105부터 "<은하>/stageN"(옛 파일의 "stageN"도 읽는다)."""
    m = re.fullmatch(r"(?:%s/)?stage(\d+)" % re.escape(galaxy), name)
    return int(m.group(1)) if m else None


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else default_path()
    with open(path, encoding="utf-8") as f:
        data = parse_cfg(f.read())
    rows = sorted((stage_num(k), v) for k, v in data.items() if stage_num(k) is not None)
    played = [v for _, v in rows if v.get("attempts", 0) > 0 or v.get("play_seconds", 0) > 0]
    avg_t = sum(v.get("play_seconds", 0) for v in played) / len(played) if played else 0
    avg_a = sum(v.get("attempts", 0) for v in played) / len(played) if played else 0

    print("file: %s" % path)
    print("%-6s %-5s %-4s %8s %8s %11s %11s  %s" % ("stage", "clear", "star", "attempts", "time", "1st-clr-try", "1st-clr-time", "long"))
    tot_t = tot_a = 0
    for n, v in rows:
        a, t = int(v.get("attempts", 0)), v.get("play_seconds", 0.0)
        tot_a += a
        tot_t += t
        cleared = v.get("cleared", False)
        fa = "%d" % v["first_clear_attempts"] if cleared and "first_clear_attempts" in v else "-"
        ft = fmt_time(v["first_clear_seconds"]) if cleared and "first_clear_seconds" in v else "-"
        long_ = "!" if (avg_t and t >= LONG * avg_t) or (avg_a and a >= LONG * avg_a) else ""
        print("%-6d %-5s %-4s %8d %8s %11s %11s  %s" % (n, "yes" if cleared else "no", "yes" if v.get("star") else "no",
                                                    a, fmt_time(t), fa, ft, long_))
    print("total: attempts=%d time=%s, average per played stage: attempts=%.1f time=%s (played %d)" % (
        tot_a, fmt_time(tot_t), avg_a, fmt_time(avg_t), len(played)))


if __name__ == "__main__":
    main()
