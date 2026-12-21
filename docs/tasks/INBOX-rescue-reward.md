# INBOX 2026-12-21 10:55 — 구조 보상 바꿈: 구조 도감 + 아이템 1개 🔍

> 원본 요구사항 = `docs/feedback/INBOX.md` 2026-12-21 10:55(구조 보상 바꿈). 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 옛 구조 보상(다음 칸 레이저 셋째 발 막기·봉인/빙결 절반)을 지우고, 구조 = 도감에 생명체 한 마리 + 그 칸 **첫 구조** 때 아이템 1개. 물리·해법·저장 키(`rescued`)·끄는 동안 추진 ×0.75는 그대로.
- **지울 것:** `StageBase.ally_help`(봉인·빙결 절반), `GameState.prev_rescued`, `Turret`의 `ally_blocked`·`shot_no`·초록 방패, ReplayRunner `ALLY` 줄과 `ally_*` OBJ 5줄. 시뮬 sim30~의 `ally` 인자는 기본 끔이라 그대로 둔다(엔진과 같은 값).
- **표 하나 = `scenes/core/Rescues.gd`:** 12줄 `{name(번역 키), tex, stage("" = 아직 칸 없음), item}`. 캡슐 그림·도감·보상이 모두 이 표를 읽는다. 새 칸에 캡슐을 넣을 때 `stage`만 채운다. `checks.sh` C21 = 캡슐이 있는 씬 ↔ 표의 stage가 1:1, 전부 ≤ 140(사람 결정 11:05).
- **생명체 12마리:** `assets/svg/creatures/*.svg`(viewBox 96, 192px로 그림), 같은 세계관 = 흰 눈 + ink 눈동자, 둥근 실루엣, 밝은 림. 특징을 하나씩 나눔. 캡슐 SVG는 빈 창만 남기고 창 안에 그 칸의 생명체를 놓는다(작게 줄여도 깨끗하게 밉맵).
- **아이템:** 우주선 아이템 둘(연료 1.5배·보호막)만, 표에서 번갈아 6/6. 천체 아이템은 뺀다 — 기믹을 약하게 만드는 보상이 이번에 지우는 문제 그 자체이고, 우주선 아이템은 어느 칸에서든 쓸 수 있다.
- **도감 화면:** `scenes/ui/RescueBook`, 시작 메뉴 "구조 도감 n / 12". 4 × 3 카드 + 오른쪽 큰 그림. 못 구한 칸 = 실루엣 + `???`. 12칸 다 채우면 완료 표시(특별 보상 자리). 새 글자는 `tr()` 13개 언어.
- **Goal 화면:** 클리어 패널에 생명체 그림 + 이름 + "아이템 ×1"(처음) / "이미 도감에 있음"(다시).
- **검증:** 리플레이 1~124 + objects, FlowRunner(첫 구조 = 아이템 1개, 두 번째 = 0개, 도감 화면 열림), `checks.sh`, 스크린샷(도감·12마리·지급 표시·캡슐).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [12마리·완료 상태](../screenshots/INBOX-rescue-12creatures.png) · [도감(5마리)](../screenshots/INBOX-rescue-book.png) · [첫 구조 결과 화면](../screenshots/INBOX-rescue-clear.png) · [끌고 가는 캡슐](../screenshots/INBOX-rescue-tow.png)
- 아이템 = 우주선 아이템 둘 번갈아 / 천체 아이템 / 고르기 → **우주선 아이템** → 어느 칸에서든 쓸 수 있고 기믹을 약하게 하지 않는다. 71 연료 · 73 보호막 · 75 연료 · 80 보호막 · 83 연료.
- 도감 자리 = 시작 메뉴 / 선택 화면 → **시작 메뉴 한 줄**(n / 12 보임) → 선택 화면은 이미 꽉 차 있고, TS의 수집품 화면이 생기면 함께 옮길 수 있다.
- 못 구한 칸 = 숨김 / 실루엣 → **실루엣 + `???`**, 칸이 있으면 "Stage n에서 신호가 잡힘", 없으면 "아직 신호가 없음".

## 구현 결과 (2026-12-21)
- **만든 것:** `core/Rescues.gd`(표), `ui/RescueBook`, `assets/svg/creatures/` 12개(`.import` 밉맵 켬), 클리어 패널 줄(`HUD._rescue_row`), 메뉴 항목, 번역 키 23개 × 13언어 + 글꼴 서브셋, `checks.sh` C21, FlowRunner `rescue:` 검사 7줄.
- **지운 것:** `ally_help`·`prev_rescued`·`ally_blocked`·`shot_no`·초록 방패·ReplayRunner `ALLY` 줄(72·74·76·81·84)·`ally_*` OBJ 5줄.
- **회귀:** 헤드리스 리플레이 1~124 모두 clean(all_win·deterministic·idle_fails·all_star·base_no_star·wrong_fails true), OBJ 212줄 objects_ok=true, FlowRunner ok=true(PASS 169 — 구조 다섯 칸 모두 WIN + 아이템 정확히 1개, 71 두 번째 구조는 0개).
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓ · 회귀 ✓
- **알려진 점:** 이미 구조한 기록(`rescued`)이 있는 저장은 도감에는 바로 보이지만 그 칸의 아이템은 받지 않는다("처음 구조"가 이미 지남). 아이템 이름·한중일 글자 굵기는 BACKLOG.
