# T22. 20칸 확장 + 선택 화면 페이지 + 별 해법 두 개 형식

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 칸 20개·엔딩 = Stage 20, 선택 화면 10칸 × 2페이지(단원 표시, 키·버튼 전환), Stage 11~용 기본·별 해법 두 개 형식(ReplayRunner·checks.sh), 단원 보상 표 일반화. 리플레이 1~10 그대로, FlowRunner ok=true.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `SLOT_COUNT` 20, `SLOT_NAMES` 20(11~20은 빈 이름 = 스테이지 태스크가 채움), `UNITS` 표(단원 번호·첫·끝 칸), `unit_of(slot)`, `last_reward`(이번 클리어로 받은 단원 보상, HUD 안내용). `UNIT_REWARDS`는 그대로 표 하나(stage15·stage20 줄은 T29·T36이 아이템을 만들 때 넣는다 — 지금 넣으면 없는 아이템 id가 인벤토리에 쌓인다).
  - `scenes/stages/StageBase.gd` — export `star_solution_thrust`, `star_launch_frame`(별 해법; 비면 기본 해법이 별도 먹는 1~10 형식).
  - `scenes/tests/ReplayRunner.gd` — 별 해법이 있으면 기본 ×2(WIN star=false) + 별 ×2(WIN star=true) + IDLE. DONE 줄에 `base_no_star=` 추가.
  - `scenes/ui/StageSelect.gd` — 페이지(10칸, 5×2). 그리드 양옆 ← → 버튼, Q/E·PageUp/PageDown, 가장자리 칸에서 ←/→. 제목 아래 "단원 1 · Stage 1–10" / "단원 2 · 11–15   단원 3 · 16–20". 처음 페이지 = 열린 칸 중 가장 뒤 칸의 페이지.
  - `scenes/ui/HUD.gd` — 클리어 패널에 단원 보상 한 줄(`GameState.last_reward`).
  - `scenes/tests/FlowRunner.gd` — 20칸·페이지 검사, Stage 10 클리어 → "스테이지 선택" → 선택 2페이지, 엔딩은 stage20.
  - `loop/checks.sh` C8 — stage1~20, 11~는 `star_solution_thrust`도.
- **접근 방법:** 별 해법은 ReplayRunner가 add_child 전에 `solution_thrust`·`launch_frame`을 별 해법 값으로 바꿔 돌린다(아이템 테스트와 같은 방식, StageBase 로직 무변경). 페이지는 칸 20개를 한 그리드에 만들고 보이는 칸만 바꾼다.
- **검증 방법:** checks.sh, 헤드리스 ReplayRunner(1~10 WIN star, DONE 줄 전부 true), 에디터 FlowRunner `DONE ok=true`, 선택 화면 1·2페이지 스크린샷.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [1페이지(새 진행도)](../screenshots/T22-pages-p1.png), [2페이지(Stage 10 클리어 뒤)](../screenshots/T22-pages.png)
- **페이지 전환 방식:** 한 화면 20칸(4줄, 칸 높이 축소) / 스크롤 / **10칸 페이지 + 양옆 화살표** → 페이지. 칸 크기(168×150)와 1~10 화면을 그대로 두고, 단원 단위(10칸)로 끊겨 "다음 단원"이 한눈에 보인다.
- **화살표:** 그리드 양옆 큰 버튼(56×96). 넘길 곳이 없으면 숨기지 않고 투명·비활성(숨기면 그리드가 옆으로 밀린다). 키는 Q/E·PageUp/PageDown + 가장자리 칸의 ←/→(방향키만 쓰는 사람도 자연스럽게 넘어간다).
- **단원 표시:** 페이지 제목 줄 하나("단원 1 · 1–10" / "단원 2 · 11–15  단원 3 · 16–20"). 2페이지는 줄마다 단원이 바뀌어 한 줄 제목으로 충분하다. 줄 옆 라벨은 그리드 폭을 늘려 버렸다.
- **처음 페이지:** 열린 칸 중 가장 뒤 칸의 페이지 → Stage 10 클리어 뒤에는 2페이지(11 "준비 중"에 포커스). 다음 단원이 열렸다는 걸 바로 보여 준다.
- **발견·수정:** 2페이지 첫 스크린샷에서 포커스된 "준비 중" 칸이 밝은 배경 위 같은 색 글자로 비어 보였다 → 모든 칸이 포커스 때 글자를 ink로 바꾸고, 풀리면 원래 색(메타에 저장)으로 되돌린다(전에는 CLEAR 글자가 포커스 뒤 흰색으로 바뀌던 것도 같이 고쳐짐).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `GameState` SLOT_COUNT 20·SLOT_NAMES 20(11~20 빈 이름)·`UNITS`·`unit_of()`·`last_reward`. `StageBase` export `star_solution_thrust`·`star_launch_frame`. `ReplayRunner` 두 해법(STAR 줄, `base_no_star=`). `StageSelect` 페이지. `HUD` 클리어 패널 "단원 보상 …" 한 줄. `FlowRunner` 페이지 검사·Stage 10 클리어 → 선택 2페이지·엔딩 stage20. `checks.sh` C8 1~20(11~ 별 해법 필수).
- **두 해법 형식 검증:** Stage10.tscn에 잠깐 `star_solution_thrust = (0,76)`을 넣어 헤드리스로 돌림 → STAR 줄 2개 WIN star=true, `base_no_star=false`(기본 해법도 별을 먹었으니 정상 판정). 바로 원래 파일로 되돌림.
- **UNIT_REWARDS:** stage15·stage20 줄은 아직 없다(아이템 id가 T29·T36에서 생김). 코드는 표만 채우면 된다.
- **스크린샷:** `docs/screenshots/T22-pages.png`(2페이지), `T22-pages-p1.png`(1페이지)
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~10 WIN star, DONE 전부 true) · 회귀 ✓(FlowRunner `DONE ok=true`)
- **알려진 한계·BACKLOG로 보낸 것:** 클리어 패널의 "단원 보상" 줄은 FlowRunner가 `last_reward` 값만 확인했다(패널이 0.6초 떠서 스크린샷 못 잡음). FlowRunner "restart: back to prep at frame 0"가 2번 실패 후 1번 통과(fps 의존, BACKLOG).
