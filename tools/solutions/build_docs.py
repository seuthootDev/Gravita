"""README(13개 언어)와 스테이지별 해답 문서를 만든다. 프로젝트 폴더에서: python tools/solutions/build_docs.py
해답 = 씬에 저장된 값 + found.json(씬에 없는 쉬운 일반·아이템 해답). 글 = texts.py. 결과 = README.md, docs/readme/, docs/solutions/."""
import csv
import json
import os
import re

from texts import LANG_NAMES, LANGS, item, t

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = "docs/solutions"
# GIF 자리 = Cloudinary(upload_gifs.py가 올린다). 다른 곳으로 옮기면 이 줄만 바꾼다.
GIF_BASE = "https://res.cloudinary.com/dvnfrjqcr/image/upload/v4/gravita/"  # v4 = 1배속, 게임 화면 전체, 영어 UI 포함. GIF를 바꿔 올리면 숫자를 올린다(옛 그림이 캐시에 남지 않게)
GIF_NEW = {27, 30, 40, 50, 60, 70, 90, 93, 95, 98, 101, 104, 108, 114, 115, 117, 118, 120, 124, 125, 127, 129, 130, 134, 135, 138, 144, 145, 146, 147, 148, 149, 150}  # 2026-12-30에 다시 올린 스테이지(5MB 넘어 GitHub에 안 보이던 것 + 배치 바꾼 93·101·117·125·130) = v5. GIF_BASE 숫자를 올리면 비운다
GIF_NEW6 = {86, 90, 93, 98, 101, 108, 114, 117, 125, 129, 130, 139, 144, 145, 146, 147, 148, 149, 150}  # 2026-12-31(v0.9.2)에 다시 올린 스테이지 = v6
PATH_BASE = "../path/"  # 결과 화면 경로 사진
LAST = 150


def frames(s, key):
    m = re.search(r"^%s = PackedInt32Array\(([^)]*)\)" % key, s, re.M)
    return [int(x) for x in m[1].split(",")] if m and m[1].strip() else []


def number(s, key):
    m = re.search(r"^%s = (-?\d+)" % key, s, re.M)
    return int(m[1]) if m else 0


def table(s, key):
    m = re.search(r"^%s = (\{.*?\})" % key, s, re.M | re.S)
    return json.loads(m[1]) if m else {}


def load():
    found = json.load(open(HERE + "/found.json", encoding="utf-8"))
    out = []
    for n in range(1, LAST + 1):
        s = open("scenes/stages/stage%d/Stage%d.tscn" % (n, n), encoding="utf-8").read()
        f = found.get(str(n), {})
        base = {"launch": number(s, "launch_frame"), "thrust": frames(s, "solution_thrust")}
        star = {"launch": number(s, "star_launch_frame"), "thrust": frames(s, "star_solution_thrust")}
        it = {"launch": number(s, "item_launch_frame"), "thrust": frames(s, "item_solution_thrust"), "items": table(s, "item_solution_items")}
        e = {"star": star if star["thrust"] else base, "normal": f.get("normal") or (base if star["thrust"] else None),
             "item": it if it["items"] else f.get("item"), "before": []}
        for k in ("tess_solution", "tess_solution_b"):  # 테서랙트: 마지막 본 맵 앞의 입력(세 해답 공통)
            d = table(s, k)
            if d:
                e["before"].append({"launch": d["launch_frame"], "thrust": d["thrust"]})
        out.append(e)
    return out


def names():
    rows = {r[0]: r for r in csv.reader(open("assets/i18n/strings.csv", encoding="utf-8"))}
    head = rows["keys"]
    src = open("scenes/core/GameState.gd", encoding="utf-8").read()
    slots = re.findall(r'"([^"]*)"', re.search(r"const SLOT_NAMES[^=]*= \[(.*?)\]", src, re.S)[1])
    assert len(slots) == LAST
    return {l: [rows[x][head.index(l)] for x in slots] for l in LANGS}


def bar(lang, link):
    return " · ".join("**%s**" % nm if l == lang else "[%s](%s)" % (nm, link(l)) for l, nm in zip(LANGS, LANG_NAMES))


def steps(e, before, lang):
    parts = before + [e]
    rows = ["| %s | %s | %s |" % (t("step", lang), t("start", lang), t("length", lang)), "|---|---|---|"]
    sec = lambda f: "%.2f %s" % (f / 60.0, t("sec", lang))
    for i, p in enumerate(parts):
        pre = "%s %d: " % (t("part", lang), i + 1) if before else ""
        rows.append("| %s%s | %s | |" % (pre, t("launch", lang), sec(p["launch"])))
        th = p["thrust"]
        for j in range(0, len(th), 2):
            num = " %d" % (j // 2 + 1) if len(th) > 2 else ""
            rows.append("| %s%s%s | %s | %s |" % (pre, t("boost", lang), num, sec(th[j]), sec(th[j + 1] - th[j])))
    return "\n".join(rows)


def write(path, text):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write(text.rstrip() + "\n")


def stage_page(n, e, nm, lang):
    page = "stage-%03d.md" % n
    nav = []
    if n > 1:
        nav.append("[← %d](stage-%03d.md)" % (n - 1, n - 1))
    nav.append("[%s](README.md)" % t("all", lang))
    if n < LAST:
        nav.append("[%d →](stage-%03d.md)" % (n + 1, n + 1))
    nav = " · ".join(nav)
    o = [bar(lang, lambda l: "../%s/%s" % (l, page)), "", "# %s %d: %s" % (t("stage", lang), n, nm), "", "> %s" % t("spoiler", lang), "", nav]
    for kind in ("star", "normal", "item"):
        o += ["", "## " + t(kind, lang), ""]
        s = e[kind]
        if s is None:
            o.append(t("same" if kind == "normal" else "none", lang))
            continue
        if kind == "item":
            used = []
            for k, v in s["items"].items():
                if item(v, lang) not in used:
                    used.append(item(v, lang))
            o.append("**%s:** %s." % (t("used", lang), ", ".join(used)) + ("" if all(k.startswith("@") for k in s["items"]) else " " + t("ring", lang)))
            o.append("")
        o += ["![%s](%sstage%03d_%s.gif)" % (t(kind, lang), GIF_BASE.replace("/v4/", "/v6/" if n in GIF_NEW6 else "/v5/" if n in GIF_NEW else "/v4/"), n, kind), "", "![%s](%sstage%03d_%s.webp)" % (t("route", lang), PATH_BASE, n, kind), "", steps(s, e["before"], lang)]
    o += ["", t("time_note", lang), "", t("route_note", lang) + (" " + t("route_last", lang) if e["before"] else ""), "", nav]
    write("%s/%s/%s" % (OUT, lang, page), "\n".join(o))


def index_page(data, nm, lang):
    o = [bar(lang, lambda l: "../%s/README.md" % l), "", "# Gravita: " + t("solutions", lang), "", "> " + t("spoiler_index", lang), "",
         "| %s | %s | %s | %s | %s |" % (t("stage", lang), t("name", lang), t("star", lang), t("normal", lang), t("item", lang)), "|---:|---|:-:|:-:|:-:|"]
    for n, e in enumerate(data, 1):
        o.append("| %d | [%s](stage-%03d.md) | ✓ | %s | %s |" % (n, nm[n - 1], n, "✓" if e["normal"] else "=", "✓" if e["item"] else "–"))
    o += ["", "`=` %s `–` %s" % (t("same", lang), t("none", lang))]
    write("%s/%s/README.md" % (OUT, lang), "\n".join(o))


RELEASE = "https://github.com/seuthootDev/Gravita/releases/latest"
SPONSOR = "https://github.com/sponsors/seuthootDev"


def readme(lang):
    top = lang == "en"
    root = "" if top else "../../"
    link = lambda l: root + "README.md" if l == "en" else ("docs/readme/" if top else "") + "README.%s.md" % l
    T = lambda k: t(k, lang)
    pic = lambda i: '<img src="%sdocs/readme/play%d.gif" width="49%%" alt="Gravita">' % (root, i)
    o = ["![Gravita](%sdocs/readme/banner.webp)" % root, "", bar(lang, link), "", "# Gravita", "", "**%s**" % T("tagline"), "", T("about"), "",
         '<p align="center">', pic(1), pic(2), pic(3), pic(4), "</p>", "",
         "## " + T("features_h"), ""] + ["- " + T("f%d" % i) for i in range(1, 6)]
    o += ["", "## " + T("dl_h"), "", "1. " + T("dl1") % RELEASE, "2. " + T("dl2"), "", T("dl3")]
    o += ["", "## " + T("sup_h"), "", T("sup") % SPONSOR]
    o += ["", "## " + T("controls_h"), "", "| | |", "|---|---|", "| %s | `Enter` |" % T("launch"), "| %s | %s |" % (T("boost"), T("k_boost")),
          "| %s | `R` |" % T("restart"), "| %s | `Esc` |" % T("menu"), "| %s | `F11` |" % T("fullscreen"), "", T("set_note")]
    o += ["", "## " + T("run_h"), ""] + ["%d. %s" % (i, T("run%d" % i)) for i in (1, 2, 3)]
    o += ["", "## " + T("stuck_h"), "", T("stuck") % ("%sdocs/solutions/%s/README.md" % (root, lang))]
    o += ["", "## " + T("license_h"), "", "| | |", "|---|---|", "| %s | [GPL-3.0](%sLICENSE) |" % (T("l_code"), root),
          "| %s | [CC BY-NC-SA 4.0](%sassets/LICENSE) |" % (T("l_assets"), root), "| %s | %s |" % (T("l_name"), T("l_reserved")), "",
          T("l_third") % (root + "assets/fonts", root + "assets/audio/CREDITS.md")]
    write("README.md" if top else "docs/readme/README.%s.md" % lang, "\n".join(o))


def main():
    data, nm = load(), names()
    for lang in LANGS:
        readme(lang)
        index_page(data, nm[lang], lang)
        for n, e in enumerate(data, 1):
            stage_page(n, e, nm[lang][n - 1], lang)
    print("stages", len(data), "same normal", [n for n, e in enumerate(data, 1) if not e["normal"]], "no item", [n for n, e in enumerate(data, 1) if not e["item"]])


if __name__ == "__main__":
    main()
