# T22. 20칸 확장 + 선택 화면 페이지 + 별 해법 두 개 형식

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 칸 20개·엔딩 = Stage 20, 선택 화면 10칸 × 2페이지(단원 표시, 키·버튼 전환), Stage 11~용 기본·별 해법 두 개 형식(ReplayRunner·checks.sh), 단원 보상 표 일반화. 리플레이 1~10 그대로, FlowRunner ok=true.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `SLOT_COUNT` 20, `SLOT_NAMES` 20(11~20은 빈 이름 = 스테이지 태스크가 채움), `UNITS` 표(단원 번호·첫·끝 칸), `unit_of(slot)`, `last_reward`(이번 클리어로 받은 단원 보상, HUD 안내용). `UNIT_REWARDS`는 그대로 표 하나(stage15·stage20 줄은 T29·T36이 아이템을 만들 때 넣는다 — 지금 넣으면 없는 아이템 id가 인벤토리에 쌓인다).
  - `scenes/stages/StageBase.gd` — export `star_solution_thrust`, `star_launch_frame`(별 해법; 비면 기본 해법이 별도 먹는 1~10 형식).
  - `scenes/tests/ReplayRunner.gd` — 별 해법이 있으면 기본 ×2(WIN star=false) + 별 ×2(WIN star=true) + IDLE. DONE 줄에 `base_no_star=` 추가.
  - `scenes/ui/StageSelect.gd` — 페이지(10칸, 5×2). 그리드 양옆 ◀ ▶ 버튼, Q/E·PageUp/PageDown, 가장자리 칸에서 ←/→. 제목 아래 "단원 1 · Stage 1–10" / "단원 2 · 11–15   단원 3 · 16–20". 처음 페이지 = 열린 칸 중 가장 뒤 칸의 페이지.
  - `scenes/ui/HUD.gd` — 클리어 패널에 단원 보상 한 줄(`GameState.last_reward`).
  - `scenes/tests/FlowRunner.gd` — 20칸·페이지 검사, Stage 10 클리어 → "스테이지 선택" → 선택 2페이지, 엔딩은 stage20.
  - `loop/checks.sh` C8 — stage1~20, 11~는 `star_solution_thrust`도.
- **접근 방법:** 별 해법은 ReplayRunner가 add_child 전에 `solution_thrust`·`launch_frame`을 별 해법 값으로 바꿔 돌린다(아이템 테스트와 같은 방식, StageBase 로직 무변경). 페이지는 칸 20개를 한 그리드에 만들고 보이는 칸만 바꾼다.
- **검증 방법:** checks.sh, 헤드리스 ReplayRunner(1~10 WIN star, DONE 줄 전부 true), 에디터 FlowRunner `DONE ok=true`, 선택 화면 1·2페이지 스크린샷.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: (마감 시)
- 검토한 대안 → 추천안 → 이유: (마감 시)

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:** `docs/screenshots/T22-pages.png`
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**
