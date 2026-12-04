# T21. 2차 마감 QA 🔍

> PLAN.md의 T21 절이 원본 요구사항이다. 이 문서는 **어떻게 했는가**와 **사람 확인 목록**을 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 리플레이 10개 `WIN star=true` + 결정성 + IDLE 실패, FlowRunner `ok=true`(시작→…→Stage 10→엔딩→보상), 흐름 스크린샷 체크리스트, 공통 주의점 1~5 재확인, BACKLOG 분류, 사람 확인 목록. 마감 시 `DONE` + `loop/STOP`.
- **변경할 파일:** 이 문서, `docs/PROGRESS.md`, `docs/screenshots/T21-*.png`. 코드 변경은 QA에서 결함이 나올 때만(최소 수정).
- **접근 방법:**
  - 리플레이: 콘솔 exe 헤드리스로 ReplayRunner(빠름) + 에디터 `project_run`으로 한 번 더(로그 에러 확인).
  - 흐름: 에디터 `project_run` FlowRunner → `[FLOW] DONE ok=true`. 공통 주의점 1~5는 FlowRunner 검사 항목과 1:1로 대응시켜 표로 적는다.
  - 스크린샷: 시작·선택(10칸)·Stage 10 준비 단계를 직접 실행해 찍고, 아이템·별·엔딩은 T11/T20 스크린샷 중 이번 코드와 같은 것을 재사용(코드 변경 없음을 git log로 확인).
  - BACKLOG: 항목마다 고침/닫음/사람 결정/다음 목표로 분류.
- **검증 방법:** 위 출력 줄, 로그 에러 0, 스크린샷 직접 확인.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [Stage 10 준비 단계 + 아이템 바·걸린 링](../screenshots/T21-01-stage10-prep-items.png) · [선택 10칸](../screenshots/T21-02-select.png) · [비행 중 걸린 아이콘(수정 후)](../screenshots/T21-03-item-flight.png)
- **발견한 결함 → 고침:** 아이템을 건 채 출발하면 천체 옆 아이콘이 **흰 사각형**으로 바뀌었다(FlowRunner 화면에서 발견, 임시 씬으로 재현). 원인: `ItemMark._draw`가 아이콘을 지역 변수로만 `load`했다. 준비 단계에는 아이템 바 버튼이 같은 텍스처를 붙잡고 있어서 괜찮았지만, 출발 때 바를 지우면 텍스처가 해제되고 캔버스는 해제된 RID를 그렸다. → `ItemMark._icon` 멤버로 붙잡는다(`item` setter에서 로드). 대안 "HUD가 텍스처를 캐시"는 다른 곳에도 같은 함정을 남기므로 그리는 노드가 직접 소유하는 쪽을 골랐다. 수정 후 비행 2.7초까지 아이콘 정상(스크린샷 3).
- 준비 단계(스크린샷 1·Stage 3 FlowRunner 화면): 아이템 바·출발 패널·별·Goal 겹침 없음, 글자 잘림 없음. 선택 화면(스크린샷 2): 10칸, 잠금·별·CLEAR 표시 정상.
- 시작·클리어·엔딩 화면은 T9·T11 뒤 코드가 바뀌지 않아(git log) `T9-01-start.png`, `T11-clear.png`, `T11-ending.png`를 그대로 쓴다. 엔딩 도착은 FlowRunner가 기계로 본다.

## 공통 주의점 1~5 재확인 (FlowRunner 2회, 에디터)
| # | 내용 | FlowRunner 줄 |
|---|---|---|
| 1 | 준비 단계 겹침 무실패 | `prep: overlap with planet/asteroid does not fail`, `prep: world runs ... asteroid moves before launch` |
| 2 | R = frame 0 복원, Enter 연타·결과 패널 위 Enter | `restart: back to prep at frame 0`, `world positions match`, `enter: launched once`, `result panel: enter does not relaunch` |
| 3 | 옛 저장 파일 이전 | `migrate: old stars -> cleared, no star, slot3 unlocked, best kept` |
| 4 | 별 먹고 실패·R | `star: collected on launch, not saved after fail`, `R right after fail resets star_collected` |
| 5 | 아이템 R 유지·실패 유지·클리어 소모·0개 거절 | `armed + fail keeps count and arming`, `R keeps armed item`, `clear consumes (down 1->0 ...)`, `count 0 cannot be armed` |
- 진행도 유지: FlowRunner 첫 줄 `persisted from previous run: file=true ... inventory_up=2 inventory_down=1`(직전 프로세스 기록을 새 프로세스가 읽음).

## BACKLOG 분류
| 항목 | 결정 |
|---|---|
| [T9] Stage3 소행성 회피 체감 | **닫음** — T13b·T13d로 처리됨 |
| [T13] stage1~5.md "남은 N%로 ★3" 흔적 | **다음 목표** — 문서 정리(수치도 T13c·T15b 전 값). 게임 동작과 무관 |
| [T13c] loop_sync `Failed loading resource` 로그 | **사람 결정** — 이번에도 `wormhole_amber.svg`로 1줄. 게임 화면 정상, loop_sync는 루프가 못 고친다 |
| [T13d] FlowRunner 첫 실행 멈춤 | **닫음** — [T17] 로그 지연과 같은 현상으로 보임. 이번 2회 모두 `DONE ok=true`(멈춘 뒤 마지막 줄 나옴) |
| [T17] 마지막 `[FLOW]` 줄 지연 | **알려진 한계** — 선택 화면이 보이면 `stop` 뒤 읽는다(ARCHITECTURE에 둠) |
| [T15b] Stage 4·5 블랙홀 영향권이 출발 패널 뒤 | **사람 결정** — 패널 이동은 전 스테이지 레이아웃에 영향 |
| [T15b] Stage 4 바로 밀어도 깨짐 | **사람 플레이** — 체감 확인 후 Goal 재배치 |
| [T15b] Stage 7 달 궤도선·영향권 겹침 | **다음 목표** — 시인성 다듬기 |
| [T15c] Stage3 소행성 위협감 약함 | **사람 플레이** |
| [T19] Python 시뮬에 아이템 배율 없음 | **다음 목표** — 단원 2 탐색 때 |

## 사람 확인 목록 (2차 마감)
**Stage 8~10 플레이 포인트** (해법은 각 `docs/stages/stageN.md` "해법")
- **8 나눠 쓰기:** 출발하자마자 Space 약 1초 → 손 떼고 큰 행성(오른쪽 위) 궤도를 한 바퀴 돈다 → 행성 왼쪽에서 아래로 내려올 때(약 4.9초) 0.4초 다시 누른다. 막히기 쉬운 곳: 한 번에 다 누르면 어떤 길이도 실패. 두 번째 누르기 창은 넓다(한 바퀴 뒤도 됨).
- **9 두 달:** 출발을 3.1~4.2초 사이에 하고 바로 꾹(1.2~1.5초). 막히기 쉬운 곳: 바로 출발은 연료를 다 써도 실패, 늦으면(4.7초~) 왼쪽 달에 부딪힘. 창이 약 1.1초로 좁다 — 어렵다면 넓힐지 결정.
- **10 갈림길:** 바로 출발 + 약 1.3초(1.1~1.4초) 누르기 → 파란 입구 → 별 → Goal. 짧게(0.6~0.8초) 누르면 주황 입구 → 블랙홀. 끝까지 누르면 지나쳐 맵 밖.
- 연료 사용(해법): 6 87% · 7 83% · 8 83% · 9 90% · 10 84%(기준 70~95%).

**아이템 사용법** (Stage 10 첫 클리어 → 중력 강화 ×2, 약화 ×1)
- 준비 단계 오른쪽 아래 아이템 바: 숫자 키 `1`/`2` 또는 버튼으로 고르고 천체를 클릭하면 건다. 걸린 천체를 다시 클릭(같은 아이템) = 해제. `Tab` = 대상 순환, 같은 숫자 키 = 커서 천체에 걸기, `Backspace` = 해제, `Esc` = 선택 취소.
- 배율 강화 ×1.5 / 약화 ×0.5. `R`·실패에도 유지, **클리어할 때만** 개수가 준다. 다른 스테이지로 가면 해제.
- 확인해 볼 것: 배율 크기, 보상 개수(2+1), 아이템 바 위치가 오른쪽 아래 천체를 가리는 점(지금 스테이지엔 없음).

**에셋 선택 대기** (PROGRESS 목록 그대로)
- `assets/svg/space/wormhole_amber.svg` — Stage 10 두 번째 웜홀 쌍
- `assets/svg/ui/item_gravity_up.svg`, `item_gravity_down.svg` — 아이템 아이콘

**사람 결정이 필요한 BACKLOG:** 위 표의 "사람 결정"·"사람 플레이" 4개.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `scenes/ui/ItemMark.gd`(아이콘 텍스처를 멤버로 소유 — 출발 뒤 흰 사각형 수정). 이 문서·스크린샷 3장.
- **ReplayRunner(헤드리스):** 10개 모두 `WIN star=true` ×2 · IDLE 실패, `ITEM stage10 {Planet: gravity_down} base=FAIL(MAP_OUT) item=WIN`, `DONE all_win=true deterministic=true idle_fails=true all_star=true items_deterministic=true items_effect=true`. 종료 때 엔진 `BUG: Unreferenced static string ... Physics2DConstraintSolveIslands` 1줄(헤드리스 종료 정리, 게임과 무관).
- **FlowRunner(에디터):** 수정 전·후 2회 `[FLOW] DONE ok=true`. 게임 로그 에러 0, 에디터 로그는 위 loop_sync 1줄뿐.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓ · 회귀 ✓
- **알려진 한계:** 위 BACKLOG 표.
