# T57. 40칸 + 선택 화면 4페이지

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 칸 40개·엔딩 = Stage 40 뒤, 선택 화면 4페이지(4페이지 제목 = 단원 6 · 31–35, 단원 7 · 36–40), Stage 30 클리어 = "스테이지 선택" → 4페이지(칸 31 "준비 중"). 리플레이 1~30 그대로, FlowRunner ok=true.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `SLOT_COUNT` 40, `SLOT_NAMES` 31~40 빈 이름, `UNITS` 6(31~35)·7(36~40). 주석 "마지막 칸 stage40".
  - `scenes/tests/FlowRunner.gd` — 40칸·4페이지 검사(E×4 → 4페이지 "단원 6"·"단원 7", 마지막 페이지에서 E 무시, 3페이지 "단원 4·5" 그대로), "final stage is stage40", stage30 클리어 패널 = "스테이지 선택" → 4페이지(기존 일반 코드가 처리).
  - `loop/checks.sh` C8 — 1~40(31~35 = T59~T63, 36~40 = T66~T70; 안 끝난 태스크는 `done_task`가 건너뜀).
  - 문서: ARCHITECTURE(칸 40, 단원 6·7, stage40 엔딩), PROGRESS.
- **접근 방법:** `StageSelect`는 `SLOT_COUNT`·`UNITS`에서 페이지 수·제목·단원 목록을 계산하고, `UNIT_NAMES`·`UNIT_SHAPES`에 6·7이 이미 있다(T55b) → 코드 무변경 예상. HUD 클리어 패널은 `has_next_stage` → `is_final_stage` → "스테이지 선택" 순서라 stage30 클리어는 자동으로 "스테이지 선택"이 된다. 단원 목록(왼쪽)이 7줄로 늘어 넘치는지 스크린샷으로 본다.
- **검증 방법:** checks.sh, 헤드리스 ReplayRunner 1~30(+ objects) DONE 전부 true, 에디터 FlowRunner `DONE ok=true`, 선택 화면 4페이지 스크린샷(FlowRunner가 남긴 Stage 30 클리어 진행도).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [4페이지(Stage 30 클리어 뒤, FlowRunner 진행도)](../screenshots/T57-pages.png) — 제목 "단원 6 · 31–35  단원 7 · 36–40", 31 "준비 중" 포커스(정보 패널 "단원 6 · 별의 곁", 출발 비활성), 왼쪽 단원 목록 7줄이 잘림 없이 들어감, 칸·이름·정보 패널 겹침 없음. 화살표는 왼쪽만(마지막 페이지).
- **페이지 모양:** 40칸 한 화면 / 스크롤 / **10칸 페이지 그대로 4페이지** → 4페이지. 단원 6·7이 5칸씩이라 2·3페이지와 같은 "줄마다 단원" 모양이고, 별자리 `UNIT_SHAPES` 6·7(T55b)이 서로 다른 모양으로 나온다.
- **Stage 30 클리어 흐름:** 엔딩 대신 "스테이지 선택" → 4페이지 31 포커스(T41의 Stage 20 흐름과 같음). 단원 보상 줄은 그대로 클리어 패널에. 별도 "다음 단원" 패널은 만들지 않음(일관성).
- **단원 목록 길이:** 7줄(01~07)이 왼쪽 열 위쪽 절반 안에 들어가 스크롤이 필요 없다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `GameState` SLOT_COUNT 40·SLOT_NAMES 31~40 빈 이름·`UNITS` 6(31~35)·7(36~40). `StageSelect`·`HUD`·`Ending` 코드 무변경(`SLOT_COUNT`·`UNITS`에서 계산, 단원 이름·별자리 6·7은 T55b에 이미 있음). `FlowRunner` 40칸·4페이지 검사(3페이지 = 단원 4·5, 4페이지 = 단원 6·7, 31~40 비활성), "final stage is stage40", Stage 30 클리어 → "스테이지 선택" → 4페이지. `checks.sh` C8 1~40(31~35 = T59~T63, 36~40 = T66~T70).
- **함께 고친 것:** `StartScreen._continue_index` 다 깼을 때 돌아가는 칸이 `SLOT_COUNT - 1`(= 아직 없는 stage40)이 되므로 **마지막으로 만든 칸**(`STAGES[-1]`)으로 바꿈.
- **스크린샷:** `docs/screenshots/T57-pages.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(헤드리스 1~30 + objects 31개 동시 실행, DONE 전부 true) · 회귀 ✓(FlowRunner `DONE ok=true`, 에디터·게임 로그 에러 0)
- **알려진 한계:** 엔딩은 Stage 40이 생길 때까지 플레이로 못 간다(FlowRunner가 `goto_ending()`으로 직접 확인). 엔딩 스크린샷은 T70에서.
