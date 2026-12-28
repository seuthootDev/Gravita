extends RefCounted

## class_name 없이 preload로 쓴다(`const GalaxyTheme := preload(...)`): 새 전역 클래스는 에디터 재스캔 전 헤드리스 실행에서 안 보인다.
## 은하 테마 표(T105). 은하마다 배경·별·격자·UI 강조색을 한 곳에 둔다. 은하 목록은 GameState.GALAXIES.
## 지금 은하는 우리은하 하나 — 아래 값이 T105 전에 UiKit·starfield_bg.gdshader에 하드코딩돼 있던 값 그대로다(화면 변화 없음).
## UiKit 색 토큰은 const라 MILKYWAY에서 읽는다. 다음 은하를 넣을 때 토큰을 static var로 바꿔 GameState.galaxy를 따르게 한다.
## sky_* = 별 배경 셰이더 uniform(GameState.apply_theme()가 공유 재질 starfield_bg.tres에 씌운다).

const MILKYWAY := {
	"ui_bg": Color("#0B0C18"),
	"ui_text": Color("#ECEBF5"),
	"ui_muted": Color("#B9B8D0"),
	"ui_dim": Color("#77769A"),
	"ui_accent": Color("#A9B3FF"),
	"ui_peach": Color("#F0BFA0"),
	"ui_grid": Color(1, 1, 1, 0.07),
	"ui_line": Color(1, 1, 1, 0.11),
	"sky_top": Color(0.02, 0.03, 0.06, 1.0),
	"sky_bottom": Color(0.0, 0.0, 0.0, 1.0),
	"sky_star": Color(0.70, 0.85, 1.0, 1.0),
}

const THEMES := {
	"milkyway": MILKYWAY,
}


static func get_theme(id: String) -> Dictionary:
	return THEMES.get(id, MILKYWAY)
