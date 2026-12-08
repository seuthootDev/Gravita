# T73. 50칸 + 선택 화면 5페이지

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 칸 50개·엔딩 = Stage 50 뒤, 선택 화면 5페이지(5페이지 제목 = 단원 8 · 41–45, 단원 9 · 46–50), Stage 40 클리어 = "스테이지 선택" → 5페이지(칸 41 "준비 중"). 리플레이 1~40 그대로, FlowRunner ok=true.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `SLOT_COUNT` 50, `SLOT_NAMES` 40번째 = "하늘길 끝"(T70에서 빠짐, 선택 화면 이름 빈칸) + 41~50 빈 이름, `UNITS` 8(41~45)·9(46~50). 주석 "마지막 칸 stage50".
  - `scenes/ui/StageSelect.gd` — `UNIT_NAMES` 8 "바람의 길"·9 "번개의 탑", `UNIT_SHAPES` 8·9(1~7과 다른 모양: 8 = 바람에 흐르는 완만한 S자, 9 = 번개 지그재그).
  - `scenes/tests/FlowRunner.gd` — 50칸·5페이지 검사(4페이지 = 단원 6·7 이제 플레이 가능, 5페이지 = 단원 8·9 · 41~50 비활성, 마지막 페이지에서 E 무시), "final stage is stage50".
  - `loop/checks.sh` C8 — 1~50(41~45 = T75~T79, 46~49 = T81~T84, 50 = T86).
  - 문서: ARCHITECTURE(칸 50, 단원 8·9, stage50 엔딩), PROGRESS.
- **접근 방법:** T57과 같다. `StageSelect`·`HUD`·`Ending`·`StartScreen`은 `SLOT_COUNT`·`UNITS`에서 계산 → 코드 무변경 예상. HUD 클리어 패널은 `has_next_stage` → `is_final_stage` → "스테이지 선택" 순서라 Stage 40 클리어는 자동으로 "스테이지 선택" → 5페이지.
- **검증 방법:** checks.sh, 헤드리스 ReplayRunner 1~40 + objects DONE 전부 true, 에디터 FlowRunner `DONE ok=true`, 선택 화면 5페이지·4페이지(칸 40 이름) 스크린샷, 단원 목록 9줄이 넘치지 않는지.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [5페이지](../screenshots/T73-page5.png) — 제목 "단원 8 · 41–45  단원 9 · 46–50", 41~50 "준비 중"(출발 비활성), 왼쪽 단원 목록 9줄이 잘림 없이 들어가고, 화살표는 왼쪽만(마지막 페이지). [4페이지](../screenshots/T73-page4.png) — 칸 40 이름 "하늘길 끝"이 보이고 오른쪽 화살표가 생김.
- **페이지 모양:** 50칸 한 화면 / 스크롤 / **10칸 페이지 그대로 5페이지** → 5페이지(T57과 같은 이유: 단원 8·9가 5칸씩).
- **별자리 8·9:** 첫 시안의 9(번개)는 47→48 되꺾임이 짧아(띠 높이의 0.16) 47 "준비 중" 글자가 48 행성에 붙었다 → 되꺾임을 x 0.22·y 0.36로 넓힘. 8 = 낮게 깔렸다 끝에서 들리는 바람 띠, 9 = 오른쪽 아래로 꺾였다 되돌아오는 번개. 1~7(M·W·계단·호)과 겹치지 않는다.
- **Stage 40 클리어 흐름:** 엔딩 대신 "스테이지 선택" → 5페이지 41 포커스(T41·T57과 같은 일관성). 별도 "다음 단원" 패널은 만들지 않음.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `GameState` SLOT_COUNT 50·SLOT_NAMES 40 "하늘길 끝"(T70 누락) + 41~50 빈 이름·`UNITS` 8·9. `StageSelect` `UNIT_NAMES` 8·9·`UNIT_SHAPES` 8·9. `HUD`·`Ending`·`StartScreen` 코드 무변경. `FlowRunner` 50칸·5페이지(4페이지 = E 한 번, 5페이지 = E E 중 둘째 무시, 41~50 비활성), "final stage is stage50", Stage 40 클리어 → 5페이지. `checks.sh` C8 1~50.
- **규칙으로 올림:** 빈 칸 이름이 두 번째(T52 29칸, T70 40칸) → PROMPT ③-18 + `checks.sh` C12(STAGES의 모든 id에 SLOT_NAMES 이름, 빈 이름 넣어 실패 확인).
- **스크린샷:** `docs/screenshots/T73-page5.png`, `T73-page4.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(헤드리스 1~40 + objects 41개, DONE 전부 true) · 회귀 ✓(FlowRunner `DONE ok=true`, 게임 로그 에러 0, 에디터 로그는 옛 버퍼 1줄뿐)
- **알려진 한계:** 엔딩은 Stage 50이 생길 때까지 플레이로 못 간다(FlowRunner가 `goto_ending()`으로 직접 확인).
