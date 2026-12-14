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
- 스크린샷: `docs/screenshots/INBOX-fonts-13lang.png`(13언어 × CSV 전부 + LANG_NAME 13 + 기호 + 한국어 칸 이름) · `INBOX-fonts-start.png` · `INBOX-fonts-select.png` · Stage 92 HUD(보관 안 함, 네모 0).
- 글꼴: Pretendard(한글만 좋음, 중일 없음)·Inter(라틴만) → **Noto 가족** → 13언어 + 한중일을 한 디자인으로, 지금 화면의 가는 고딕 느낌과 가까움.
- 용량: 동적 전체(한중일 합 약 50MB) vs **서브셋**(합 약 2MB) → 서브셋 + 다시 만드는 도구 + C17. 새 글자를 넣고 안 돌리면 C17이 막아 줌.
- 한자 모양: 언어별 테마 vs **사슬 순서 바꾸기** → 테마 하나, TL이 locale만 바꾸면 따라옴.
- 처음 발견: 선택 화면 "출발 ▸"의 ▸(U+25B8)가 Noto Sans·한중일에 없고 Mono에만 있어 네모 → sans 사슬 끝에 Mono를 둠(C17은 사슬 전체 합으로 재므로 이제 실제와 같음).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계의 파일 전부. `UiKit` `SystemFont` 셋 → FontVariation 셋(`_sans` = `gravita_sans.tres` 인스턴스). `GameState._notification(NOTIFICATION_TRANSLATION_CHANGED)`.
- **튜닝 값·수치:** 서브셋 글리프/크기 — Sans 1498/764KB · Mono 1839/801KB · KR 494/167KB · JP 145/84KB · SC 163/93KB · TC 143/83KB. 게임 글자 672자(주석 뺀 리터럴). `subset.py` 약 8초.
- **스크린샷:** 위 리뷰 절. 시스템 대체가 꺼졌다는 증거 = 시험 줄의 "존"(게임에 없는 글자)만 네모.
- **DoD:** 검사 ✓(C17 새로) · 실행 ✓(시작·선택·Stage 92, 로그 에러 0) · 스크린샷 ✓ · 리플레이 ✓(stage1·92 헤드리스 WIN·deterministic — 글꼴은 물리와 무관) · 회귀 -
- **알려진 한계:** 한중일 fallback은 가는 제목(`wght 300`)에서도 보통 굵기. 1~90 한국어 글자가 키로 바뀌면(TL) KR 서브셋이 줄어든다 — TL 끝에 `subset.py` 다시. 원본 글꼴은 커밋 안 함(받는 주소 `assets/fonts/README.md`).
