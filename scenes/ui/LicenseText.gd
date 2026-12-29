class_name LicenseText
extends RefCounted

## TCc: 저작권·라이선스 글 한 곳. 메뉴 "크레딧/라이선스" 화면(Licenses.gd, full = true)과 크레딧 카드 (나)(Credits.gd, full = false)가 같이 쓴다.
## 출처 = assets/audio/CREDITS.md(곡·효과음), docs/RELEASE.md 3절(게임 라이선스·글꼴), 엔진 라이선스는 Engine에서 읽는다.
## 원문은 법적 글이라 영어 그대로, 절 제목만 tr(). 곡·효과음이 바뀌면 CREDITS.md와 함께 여기도 고친다.

const OFL_NOTO := "res://assets/fonts/OFL.txt"
const OFL_CJK := "res://assets/fonts/OFL-CJK.txt"
const OFL_HAND := "res://assets/fonts/OFL-Hand.txt"  # 크레딧 손글씨 다섯(앞 다섯 줄 = 저작권)
const TALLBEARD := "res://assets/audio/music/Tallbeard_LICENSE.txt"

const GAME := """Made by seuthootDev

Code (scripts, tools): GNU General Public License v3.0 (GPL-3.0).
Art and level data (assets/, stage scenes): Creative Commons Attribution-NonCommercial-ShareAlike 4.0 (CC BY-NC-SA 4.0).
The name "Gravita" and its logo: all rights reserved."""

const MUSIC := """"Synthwave 4k" — The Cynic Project · cynicmusic.com · pixelsphere.org (OpenGameArt). Used with attribution. Menu and ending.

"Ludum Dare 32 05" — Abstraction / Tallbeard Studios, Music Loop Bundle (abstractionmusic.com). CC0. Tesseract rooms.

Normal stage music was synthesized for this game.

"Pondering the Cosmos" — Ruskerdax (OpenGameArt). Public domain. Final stage."""

const SOUND := """Kenney — Sci-Fi Sounds (kenney.nl). CC0. Thrust, crash, laser, enemy shot, shield, capsule.

rubberduck — 60 CC0 Sci-Fi SFX (OpenGameArt). CC0. Swing-by, soft fail, star, wormhole, tesseract in/out, menu, items, star road.

All other sounds (clear chord, buttons, refuel, freeze, seal, reflector, jet, FRB, deploy, zone loops) were synthesized for this game."""

const GODOT_NOTICE := "This game uses Godot Engine, available under the following license:"


## [제목, 본문] 목록. full = 엔진 제3자 구성요소(FreeType 등)까지 — 메뉴 화면만.
static func sections(full: bool) -> Array:
	var out: Array = []
	out.append(["GRAVITA", GAME])
	var music := MUSIC
	var tb := _read(TALLBEARD)
	if tb != "":
		music += "\n\n" + tb
	out.append([TranslationServer.translate("CREDITS_MUSIC"), music])
	out.append([TranslationServer.translate("CREDITS_SOUND"), SOUND])
	out.append([TranslationServer.translate("CREDITS_FONTS"), _fonts()])
	out.append([TranslationServer.translate("CREDITS_ENGINE"), "%s\n\n%s" % [GODOT_NOTICE, Engine.get_license_text().strip_edges()]])
	if full:
		out.append(["Godot Engine — third-party components", _third_party()])
	return out


## 두 OFL 파일은 첫 줄(저작권)만 다르고 본문이 같다 → 저작권 두 줄 + 본문 한 번.
static func _fonts() -> String:
	var a := _read(OFL_NOTO)
	var b := _read(OFL_CJK)
	if a == "" or b == "":
		return "Noto Sans, Noto Sans Mono, Noto Sans KR/JP/SC/TC — SIL Open Font License 1.1"
	var a_head := a.get_slice("\n", 0)
	var b_head := b.get_slice("\n", 0)
	var body := a.substr(a_head.length()).strip_edges()
	var hand := _read(OFL_HAND).get_slice("\n\n", 0)
	return "Noto Sans, Noto Sans Mono: %s\nNoto Sans KR, JP, SC, TC: %s\n\nGravita Hand (modified subsets of Nanum Pen Script, Caveat, Yomogi, Long Cang, LXGW WenKai TC):\n%s\n\n%s" % [a_head, b_head, hand, body]


static func _third_party() -> String:
	var parts: PackedStringArray = []
	for c in Engine.get_copyright_info():
		var lines: PackedStringArray = [String(c["name"])]
		for p in c["parts"]:
			for cr in p["copyright"]:
				lines.append("© " + String(cr))
			lines.append("License: " + String(p["license"]))
		parts.append("\n".join(lines))
	var lic := Engine.get_license_info()
	var names := lic.keys()
	names.sort()
	for n in names:
		parts.append("— %s —\n%s" % [n, String(lic[n]).strip_edges()])
	return "\n\n".join(parts)


static func _read(path: String) -> String:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		return ""
	return f.get_as_text().replace("\r\n", "\n").strip_edges()


## 모든 절을 한 글로(글리프 검사용).
static func all_text(full: bool) -> String:
	var s := ""
	for sec in sections(full):
		s += String(sec[0]) + "\n" + String(sec[1]) + "\n"
	return s
