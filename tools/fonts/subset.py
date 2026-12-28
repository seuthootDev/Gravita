"""게임 글꼴 서브셋 만들기·검사 (INBOX 2026-12-14 "13개 언어 폰트").

    python tools/fonts/subset.py          # tools/fonts/src/*.ttf(원본) -> assets/fonts/*.ttf(서브셋)
    python tools/fonts/subset.py --check  # 게임 글자가 assets/fonts 사슬에 다 있는지 (checks.sh C17)

게임 글자 = assets/i18n/strings.csv 모든 언어 칸 + scenes/**/*.gd 문자열 리터럴(주석 제외)
+ scenes/**/*.tscn 문자열. 원본 글꼴은 커밋하지 않는다 — tools/fonts/README.md의 주소에서 받는다.
"""
import csv
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "tools" / "fonts" / "src"
OUT = ROOT / "assets" / "fonts"

# 기준 글꼴(라틴·키릴·그리스·기호)은 이 범위를 통째로 남긴다 — 번역이 늘어도 라틴 글자는 빠지지 않게.
BASE_RANGES = [
    (0x0020, 0x024F), (0x0300, 0x036F), (0x0370, 0x03FF), (0x0400, 0x04FF),
    (0x1E00, 0x1EFF), (0x2000, 0x206F), (0x20A0, 0x20CF), (0x2100, 0x214F),
    (0x2190, 0x21FF), (0x2200, 0x22FF), (0x2300, 0x23FF), (0x25A0, 0x25FF), (0x2600, 0x26FF),
]
# (원본, 출력, 기준 글꼴인가). 한중일은 게임이 쓰는 글자만.
FONTS = [
    ("NotoSans.ttf", "noto_sans.ttf", True),
    ("NotoSansMono.ttf", "noto_sans_mono.ttf", True),
    ("NotoSansKR.ttf", "noto_sans_kr.ttf", False),
    ("NotoSansJP.ttf", "noto_sans_jp.ttf", False),
    ("NotoSansSC.ttf", "noto_sans_sc.ttf", False),
    ("NotoSansTC.ttf", "noto_sans_tc.ttf", False),
]


# UI·크레딧 손글씨(사람 2026-12-28): 그 언어 칸 전체, 한국어는 게임 글자 전체(번역 안 된 화면 글자 포함).
# (원본, 출력, 언어들, 새 이름). 원본에 없는 글자는 HAND_MISSING에 적고 고딕으로 대신한다.
# 'Nanum'은 예약 글꼴 이름(OFL RFN)이라 서브셋은 이름을 바꿔 낸다 — 다섯 다 "Gravita Hand".
HAND = [
    ("NanumPenScript.ttf", "hand_ko.ttf", ["ko"], "Gravita Hand KR"),
    ("Caveat.ttf", "hand_latin.ttf", ["en", "es", "fr", "de", "pt_BR", "ru", "pl", "tr", "it"], "Gravita Hand"),
    ("Yomogi.ttf", "hand_ja.ttf", ["ja"], "Gravita Hand JP"),
    ("LongCang.ttf", "hand_sc.ttf", ["zh_CN"], "Gravita Hand SC"),
    ("LXGWWenKaiTC.ttf", "hand_tc.ttf", ["zh_TW"], "Gravita Hand TC"),
]


HAND_MISSING = ROOT / "tools" / "fonts" / "hand_missing.txt"


def hand_chars(langs: list[str]) -> set[str]:
    with open(ROOT / "assets" / "i18n" / "strings.csv", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    cols = [rows[0].index(x) for x in langs]
    out = {c for r in rows[1:] if r for i in cols for c in r[i] if ord(c) >= 0x20}
    return out | game_hangul() if "ko" in langs else out


def game_hangul() -> set[str]:
    return {c for c in game_chars() if "가" <= c <= "힣" or ord(c) < 0x250}


def _gd_literals(text: str) -> list[str]:
    """GDScript 문자열 리터럴만(주석 # 뒤는 버림). 따옴표 세 개·한 개, 이스케이프 처리."""
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == "#":
            j = text.find("\n", i)
            i = n if j < 0 else j
            continue
        if c in "\"'":
            q = c * 3 if text.startswith(c * 3, i) else c
            i += len(q)
            buf = []
            while i < n and not text.startswith(q, i):
                if text[i] == "\\" and i + 1 < n:
                    nx = text[i + 1]
                    if nx == "u" and re.match(r"[0-9a-fA-F]{4}", text[i + 2:i + 6]):
                        buf.append(chr(int(text[i + 2:i + 6], 16)))
                        i += 6
                        continue
                    if nx == "U" and re.match(r"[0-9a-fA-F]{6}", text[i + 2:i + 8]):
                        buf.append(chr(int(text[i + 2:i + 8], 16)))
                        i += 8
                        continue
                    buf.append(nx)
                    i += 2
                    continue
                buf.append(text[i])
                i += 1
            i += len(q)
            out.append("".join(buf))
            continue
        i += 1
    return out


def game_chars() -> set[str]:
    chars: set[str] = set()
    with open(ROOT / "assets" / "i18n" / "strings.csv", encoding="utf-8") as f:
        for row in csv.reader(f):
            for cell in row[1:]:
                chars.update(cell)
    for p in (ROOT / "scenes").rglob("*.gd"):
        for s in _gd_literals(p.read_text(encoding="utf-8")):
            chars.update(s)
    for p in (ROOT / "scenes").rglob("*.tscn"):
        for s in re.findall(r'"((?:[^"\\]|\\.)*)"', p.read_text(encoding="utf-8")):
            chars.update(s)
    return {c for c in chars if ord(c) >= 0x20 and c not in "​﻿"}


def _cmap(path: pathlib.Path) -> set[int]:
    from fontTools.ttLib import TTFont
    return set(TTFont(path).getBestCmap().keys())


def build() -> None:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    want = {ord(c) for c in game_chars()}
    base_cover: set[int] = set()
    OUT.mkdir(parents=True, exist_ok=True)
    for src, dst, is_base in FONTS:
        cmap = _cmap(SRC / src)
        if is_base:
            keep = {u for lo, hi in BASE_RANGES for u in range(lo, hi + 1)} | want
            if src == "NotoSans.ttf":
                base_cover = cmap & keep
        else:
            keep = want - base_cover
        keep &= cmap
        opt = subset.Options()
        opt.hinting = False
        opt.name_IDs = ["*"]
        opt.name_languages = ["*"]
        opt.layout_features = ["*"]
        opt.notdef_outline = True
        font = TTFont(SRC / src)
        sub = subset.Subsetter(opt)
        sub.populate(unicodes=sorted(keep))
        sub.subset(font)
        font.save(OUT / dst)
        print(f"{dst}: {len(keep)} glyphs, {(OUT / dst).stat().st_size // 1024} KB")
    build_hand()
    check()


def build_hand() -> None:
    from fontTools import subset
    from fontTools.ttLib import TTFont
    lacks = []
    for src, dst, langs, name in HAND:
        font = TTFont(SRC / src)
        keep = {ord(c) for c in hand_chars(langs)} | set(range(0x20, 0x7F))
        if dst == "hand_latin.ttf":
            keep |= set(range(0xA0, 0x180)) | set(range(0x400, 0x460)) | set(range(0x2010, 0x2027))
        cm = set(font.getBestCmap())
        miss = "".join(sorted(c for c in hand_chars(langs) if ord(c) not in cm))
        lacks.append(f"{dst}\t{miss}")
        if miss:
            print(f"{dst}: 원본에 없는 글자 {len(miss)}개(고딕으로 대신): {miss}")
        keep &= cm
        opt = subset.Options()
        opt.hinting = False
        opt.layout_features = ["*"]
        opt.notdef_outline = True
        sub = subset.Subsetter(opt)
        sub.populate(unicodes=sorted(keep))
        sub.subset(font)
        for rec in font["name"].names:
            if rec.nameID in (1, 3, 4, 16, 18, 21):
                rec.string = name
            elif rec.nameID in (6, 25):
                rec.string = name.replace(" ", "")
        font.save(OUT / dst)
        print(f"{dst}: {len(keep)} glyphs, {(OUT / dst).stat().st_size // 1024} KB")
    HAND_MISSING.write_text("\n".join(lacks) + "\n", encoding="utf-8", newline="\n")


def check() -> int:
    have: set[int] = set()
    for _, dst, _ in FONTS:
        p = OUT / dst
        if not p.exists():
            print(f"FAIL: {p.relative_to(ROOT)} 없음")
            return 1
        have |= _cmap(p)
    # 한중일 글꼴마다: 그 언어 칸 글자가 그 글꼴(또는 기준 글꼴)에 있어야 그 언어 모양으로 그린다.
    missing = sorted(c for c in game_chars() if ord(c) not in have)
    if missing:
        print("FAIL: 글꼴에 없는 게임 글자 %d개: %s — python tools/fonts/subset.py 다시 돌리기"
              % (len(missing), " ".join(f"{c}(U+{ord(c):04X})" for c in missing[:40])))
        return 1
    per_lang = {"ko": "noto_sans_kr.ttf", "ja": "noto_sans_jp.ttf",
                "zh_CN": "noto_sans_sc.ttf", "zh_TW": "noto_sans_tc.ttf"}
    base = _cmap(OUT / "noto_sans.ttf")
    with open(ROOT / "assets" / "i18n" / "strings.csv", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    head = rows[0]
    for lang, fn in per_lang.items():
        col = head.index(lang)
        cm = _cmap(OUT / fn) | base
        miss = sorted({c for r in rows[1:] if len(r) > col for c in r[col] if ord(c) >= 0x20 and ord(c) not in cm})
        if miss:
            print(f"FAIL: {lang} 글자가 {fn}에 없음: {''.join(miss[:40])} — subset.py 다시 돌리기")
            return 1
    known = dict(x.split("\t", 1) for x in HAND_MISSING.read_text(encoding="utf-8").splitlines() if "\t" in x) if HAND_MISSING.exists() else {}
    for _, dst, langs, _ in HAND:
        cm = _cmap(OUT / dst) if (OUT / dst).exists() else set()
        miss = sorted(c for c in hand_chars(langs) if ord(c) not in cm and c not in known.get(dst, ""))
        if miss:
            print(f"FAIL: 손글씨 글자가 {dst}에 없음: {''.join(miss[:40])} — subset.py 다시 돌리기")
            return 1
    print(f"OK: 게임 글자 {len(game_chars())}개 전부 assets/fonts에 있음")
    return 0


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(check())
    build()
