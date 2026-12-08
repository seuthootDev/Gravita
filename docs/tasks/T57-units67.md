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
- (마감 시 작성)

## 구현 결과 (마감 시 작성)
