# INBOX 2026-12-14. 13개 언어 폰트 포함

> 원본 요구 = `docs/feedback/INBOX.md` 2026-12-14 "13개 언어 폰트를 게임에 포함". 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 시스템 글꼴 없이도 13개 언어 + 지금 게임의 한국어 글자가 네모 없이 보인다. OFL 글꼴을 `assets/fonts/`에 넣고, 쓰는 글자만 남긴 서브셋으로 용량을 줄인다.
- **글꼴(추천안):** Noto Sans(라틴·라틴 확장·키릴·그리스) · Noto Sans Mono(숫자·라벨) · Noto Sans KR/JP/SC/TC(한중일). 출처 = google/fonts `ofl/` 가변 글꼴(`wght` 축 유지 → 가는 제목 = `wght 300`). 모두 SIL OFL 1.1.
- **변경할 파일:**
  - `tools/fonts/subset.py` — 게임 글자 모으기(`strings.csv` 전부 + `scenes/**/*.gd` 문자열 리터럴(주석 제외) + `*.tscn` 문자열) → 글꼴마다 서브셋 `assets/fonts/*.ttf`. `--check`면 쓰는 글자가 사슬 어딘가에 다 있는지만 본다.
  - `tools/fonts/src/` — 원본 글꼴(커밋 안 함, `.gdignore`) · `assets/fonts/OFL.txt`·`README.md`(출처·라이선스).
  - `assets/fonts/*.ttf.import` — `allow_system_fallback=false`.
  - `assets/fonts/gravita_sans.tres`·`gravita_light.tres`·`gravita_mono.tres` — FontVariation(기준 글꼴 + 한중일 fallbacks).
  - `scenes/ui/UiKit.gd` — `SystemFont` → 위 `.tres`. `apply_locale_fonts()` = 지금 언어의 한중일 글꼴을 사슬 맨 앞에(한자 같은 코드포인트를 그 언어 모양으로).
  - `scenes/core/GameState.gd` — 시작·`NOTIFICATION_TRANSLATION_CHANGED` 때 `UiKit.apply_locale_fonts()`.
  - `project.godot` — `gui/theme/custom_font` = `gravita_sans.tres`(UiKit을 안 거치는 글자도).
  - `loop/checks.sh` C17 — `subset.py --check`(빠진 글리프 0) + 서브셋이 최신.
- **접근 방법:** 동적 글꼴 전체(한중일 각 5~10MB) 대신 서브셋(각 수백 KB 이하). `strings.csv`나 화면 글자가 바뀌면 `python tools/fonts/subset.py`를 다시 돌리고, 안 돌리면 C17이 실패한다. 언어별 테마 대신 사슬 순서 바꾸기 — 테마 하나로 끝나고 TL 언어 선택이 locale만 바꾸면 따라온다.
- **검증 방법:** 시스템 대체가 꺼진 글꼴로 13개 언어(LANG_NAME + 시작 화면) 스크린샷에 네모 0. 시작·선택·스테이지 화면 한국어 그대로 보임·잘림 없음. checks 통과.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: (구현 뒤)
- 검토한 대안 → 추천안 → 이유:

## 구현 결과 (마감 시 작성)
