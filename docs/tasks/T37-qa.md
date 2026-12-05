# T37. 3차 마감 QA 🔍

> PLAN.md의 T37 절이 원본 요구사항이다. 이 문서는 **어떻게 했는가**와 **사람 확인 목록**을 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 리플레이 1~20(11~ 기본·별) WIN + 결정성 + IDLE 실패 + 아이템·오브젝트 테스트, FlowRunner `ok=true`(시작 → … → Stage 20 → 엔딩 → 보상), 공통 주의점 1~5 재확인, BACKLOG 분류, 사람 확인 목록. 마감 시 `DONE` + `loop/STOP`.
- **변경할 파일:** 이 문서, `docs/PROGRESS.md`, `docs/screenshots/T37-*.png`. 코드는 QA에서 결함이 나올 때만 최소 수정.
- **접근 방법:** ReplayRunner 콘솔 exe 헤드리스(`timeout 420`, 결과 파일) → FlowRunner 에디터 `project_run(autosave=false)` → 시작·선택 2페이지·Stage 20 준비 단계 스크린샷을 직접 보고 판단. T21 형식으로 표를 만든다.
- **검증 방법:** `[REPLAY] DONE ...` 플래그 전부 true, `[FLOW] DONE ok=true`, 게임·에디터 로그 에러 0, 스크린샷 직접 확인.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [시작](../screenshots/T37-01-start.png) · [선택 2페이지(단원 2·3)](../screenshots/T37-02-select-page2.png) · [Stage 20 준비 단계 + 아이템 바 5종](../screenshots/T37-03-stage20-prep-items.png)
- 시작: 로고·버튼·장식 겹침 없음, 테두리·헤일로 없음. 선택 2페이지: 10칸, 단원 표시 두 줄, 잠금·별·CLEAR 정상, 글자 잘림 없음(진행도는 FlowRunner 시험 상태라 칸 상태가 들쭉날쭉한 것은 정상).
- Stage 20 준비: HUD(연료·대기·열) 겹침 없음, 서리 링(하늘빛)과 중력 점선(파랑)·화염 열 링(주황)이 구별된다. 아이템 바 5칸(×0은 흐리게)과 출발 패널 겹침 없음, 영향권 점선은 바 위를 지나지 않는다.
- 엔딩·클리어 화면 코드는 T11 뒤 바뀌지 않아(git log `scenes/ui/Ending.*`) `T11-ending.png`를 그대로 쓴다. Stage 20 클리어 → "엔딩 보기" → 엔딩 도착은 FlowRunner가 기계로 본다.
- **발견한 결함:** 없음. 코드 변경 없음.

## 공통 주의점 1~5 재확인 (FlowRunner, 에디터 1회 `DONE ok=true`)
| # | 내용 | FlowRunner 줄 |
|---|---|---|
| 1 | 준비 단계 겹침 무실패 | `prep: overlap with planet/asteroid does not fail`, `prep: world runs ... asteroid moves before launch` |
| 2 | R = frame 0 복원, Enter 연타·결과 패널 위 Enter | `restart: back to prep at frame 0`(fps 142), `world positions match`, `enter: launched once`, `result panel: enter does not relaunch` |
| 3 | 옛 저장 파일 이전 | `migrate: old stars -> cleared, no star, slot3 unlocked, best kept` |
| 4 | 별 먹고 실패·R | `star: collected on launch, not saved after fail`, `R right after fail resets star_collected` |
| 5 | 아이템 R·실패 유지·클리어 소모·0개 거절 | 단원 1 `armed + fail keeps count and arming`, `clear consumes`, `count 0 cannot be armed` · 단원 2 `clear consumes invert 1->0` · 단원 3 `R keeps fire ability off`, `clear consumes 3->2`, `ability_off refused on non-ability body` |
- 흐름: 20칸·페이지 넘김 → Stage 1 클리어 → Stage 20 별 클리어 → "엔딩 보기" → 엔딩, 단원 보상 10(강화 2·약화 1)·15(제거 2·역중력 1)·20(능력 무효 3) 첫 클리어만.

## BACKLOG 분류 (T21 분류 뒤 새 항목 + 남은 항목)
| 항목 | 결정 |
|---|---|
| [사람] Stage 9 "두 달" 어렵다 | **사람 결정** — 3차 뒤로 미룸(사람). 추천안은 BACKLOG에 있음 |
| [T13] stage1~5.md "★3" 흔적 | **다음 목표** — 문서 정리 |
| [T13c] loop_sync `Failed loading resource` | **사람 결정** — 이번 에디터 로그에도 `wormhole_amber.svg` 1줄(옛 줄, 이번 실행과 무관). 게임 정상 |
| [T15b] Stage 4·5 영향권이 출발 패널 뒤 · Stage 4 쉬움 · Stage 7 궤도선 겹침 | T21 분류 그대로(사람 결정·사람 플레이·다음 목표) |
| [T15c] Stage3 소행성 위협감 | **사람 플레이** |
| [T19] 파이썬 시뮬 아이템 배율 | **다음 목표** — 아이템 전제 스테이지를 만들 때 |
| [T17]·[T13d] FlowRunner 마지막 줄 지연 | **알려진 한계** — 이번엔 실행 중에 `DONE`까지 바로 나왔다 |
| [T22] "restart frame 0" fps 의존 실패 | **알려진 한계** — 이번 통과(frame 1, fps 142). 다시 나오면 `_wait_reload`를 physics_frame 기준으로 |
| [T24] Stage 11 저연료 WIN 30% | **닫음** — 박자 교훈은 같다(해법 76%·89%) |
| [T26]·[T28] Stage 13·15 별 창 5~8프레임, 길이 72~91은 궤도에 붙잡혀 R 필요 | **사람 플레이** — 붙잡힘이 답답하면 TIMEOUT을 짧게(예: 20초) 하는 안 추천 |
| [T27] Stage 14 끝까지 꾹 통함 · 펄서 영향권 위쪽 화면 밖 | **사람 플레이** |
| [T31] Stage 16 별 창 6프레임, 기본 쉬움 | **사람 플레이** — 입문이라 의도 |
| [T32] Stage 17 출발 뒤 0.75초 안에 밀기 | **사람 플레이** — 늦으면 출발 위치를 행성에서 더 멀리 |
| [T33] Stage 18 기다리는 동안 열이 안 오름 | **사람 플레이** — "기다림"이 읽히는지 |
| [T30] 과열 폭발이 실패 패널에 가려짐 | **사람 플레이** — 필요하면 HEAT만 패널 0.5초 지연(추천) |
| [T34] Stage 19 길이 창 0.1초(별) | **사람 플레이** — 기본은 끝까지 꾹 길(A 12~48) |
| [T35] Stage 20 출발 뒤 0.2초 안 밀기 · 늦은 갈래 우회로 | **사람 플레이** — 넓히려면 `t35sw` 재탐색 |

## 사람 확인 목록 (3차 마감)
> 진행도 파일(`%APPDATA%\Godot\app_userdata\Gravita\progress.cfg`)은 FlowRunner 시험 상태다(1·10·15·20 클리어 등). 처음부터 하려면 지우고 시작한다.

**Stage 11~20 정답 요약** (시간 = 대기 후 출발 · 밀기 시작·길이, 자세한 창은 `docs/stages/stageN.md`)
- **11 박자:** 1.6초 기다려 출발 + 바로 1.1초 꾹. 막히기 쉬운 곳: 펄서 링이 밝을 때 스치면 충돌, 일찍·약하면 다음 박자에 끌림. 별 = 1.9초 출발 + 1.3초.
- **12 되튕김:** 바로 출발 + 1.1초 꾹(1.0~1.2초). 약하면 행성 충돌, 세면 위로 빠짐. 별 = 1.25초 안팎(창 0.12초).
- **13 중간 급유:** 바로 출발 + 끝까지 꾹(정거장에서 30% 다시 참). 별 = 연료 20~25% 남기고 놓기(창 5프레임). 길이 1.2~1.35초면 행성 궤도에 붙잡혀 R.
- **14 박자 반사:** 2.3초 기다려 출발 + 1.3초 꾹(창 출발 0.75초 폭). 별 = 2.6초 출발 + 1.4초.
- **15 되돌아 급유:** 바로 출발(Goal 반대 방향) + 끝까지 꾹 → 판 → 정거장 → 큰 행성 위. 별 = 1.7초에 놓기. 첫 클리어 → 중력 제거 2·역중력 1.
- **16 서리 스침:** 바로 출발 + 끝까지 꾹(얕게 스침). 짧으면 서리에 잠겨 추락. 별 = 1.08초 → 3.4초에 0.33초 다시.
- **17 단숨에:** 출발 뒤 0.75초 안에 밀기 시작 + 끝까지 꾹(연료 0.5초). 기다리면 과열. 별 = 0.5~0.7초 기다린 뒤.
- **18 뜸 들이기:** 출발 뒤 0.8~1.8초 기다렸다 끝까지 꾹. 바로 밀면 맵 밖, 늦으면 서리 추락·과열.
- **19 서리 제동:** 출발 뒤 0.2~0.8초에 끝까지 꾹 → 판에 튕겨 얼음 아래 서리로 감속. 별 = 1.3초 기다려 덜 밀기(창 0.1초).
- **20 불 넘어 얼음:** 출발 뒤 0.2초 안에 밀기 시작 + 0.75~0.9초. 바로 끝까지 꾹은 얼음 충돌, 늦으면 맵 밖. 첫 클리어 → 능력 무효 3 → 엔딩.

**새 오브젝트**
- 펄서: 링이 밝을 때만 당긴다(박자), 켜진 채 몸에 닿으면 충돌. 반사판: 부딪히면 튕긴다(실패 아님). 충전 정거장: 지나가면 연료 +30%(한 판 한 번, 주황 → 회색).
- 얼음 행성: 서리 영역(하늘빛 링) 안에서 감속(브레이크). 화염 행성: 열 영역 안에서 열 게이지가 오르고 100%면 폭발(HEAT), 밖에서 식는다.

**아이템 5종** (준비 단계 오른쪽 아래 바, 숫자 키 1~5 또는 버튼 → 천체 클릭. `Tab` 대상 순환, 같은 천체 다시 클릭/`Backspace` 해제, `Esc` 취소. `R`·실패에도 유지, **클리어할 때만** 소모)
- 1 강화 ×1.5 · 2 약화 ×0.5 (Stage 10 보상) · 3 제거 ×0 · 4 역중력 ×−1 (Stage 15 보상, 펄서에도 걸림) · 5 능력 무효(Stage 20 보상, 얼음·화염에만 — 중력은 그대로, 능력·효과만 끔).
- 확인해 볼 것: 아이템이 너무 쉽게 만드는지(예: Stage 20 화염 무효 → 늦게 밀어도 WIN), 보상 개수.

**에셋 선택 대기** (PROGRESS 목록 그대로): `wormhole_amber.svg`, 아이템 아이콘 5종(`item_gravity_up/down/off/invert`, `item_ability_off`), `pulsar.svg`, `reflector.svg`, `charger.svg`·`charger_empty.svg`, `planets/frost.svg`·`blaze.svg`.

**사람 결정이 필요한 BACKLOG:** 위 표의 "사람 결정" 2개(Stage 9 난이도, loop_sync 로그)와 "사람 플레이" 항목들.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 이 문서·스크린샷 3장. 코드 변경 없음.
- **ReplayRunner(헤드리스):** 1~10 `WIN star=true` ×2, 11~20 기본 `WIN star=false` ×2 + `STAR WIN star=true` ×2, 20개 IDLE 실패, 아이템 6개(stage10 약화·11 제거·12/14 역중력·20 얼음/화염 무효) 효과·결정성, 오브젝트 12개 기대 프레임 일치. `DONE all_win=true deterministic=true idle_fails=true all_star=true base_no_star=true items_deterministic=true items_effect=true objects_ok=true`.
- **FlowRunner(에디터):** `[FLOW] DONE ok=true`. 게임 로그 에러 0. 에디터 로그는 옛 줄 2개뿐(loop_sync `wormhole_amber.svg`, 지워진 T34 임시 스크립트 파스 에러 — 둘 다 이번 실행 전 기록).
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓ · 회귀 ✓
- **알려진 한계:** 위 BACKLOG 표.
