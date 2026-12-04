# T19. 아이템 코어 (인벤토리·보상·효과)

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** `gravity_up`(×1.5)·`gravity_down`(×0.5) 인벤토리 저장, Stage 10 첫 클리어 보상(up 2·down 1), 준비 단계에 천체에 걸면 그 판 중력에 배율, 클리어 때만 소모, `R`을 넘어 유지. 화면(T20)은 없다 — API와 테스트만.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — 아이템 표(`ITEMS`: 배율·이름), 보상 표(`UNIT_REWARDS`), 인벤토리(`progress.cfg`의 `[inventory]` 절), 건 아이템(`armed`: 메모리만, 스테이지 하나), `arm_item`/`disarm_item`/`armed_items`/`item_count`/`available_count`, `record_clear`에서 소모 + 첫 클리어 보상.
  - `scenes/stages/StageBase.gd` — `items`(노드 경로 → 아이템 id), `_ready`에서 GameState의 건 아이템을 읽어 `_item_mult`(노드 → 배율)를 만든다. 중력 합산 때 배율을 곱한다. `arm_item`/`disarm_item`(출발 전에만) — T20 UI가 부른다.
  - `scenes/tests/ReplayRunner.gd` — 아이템 테스트 리플레이 `ITEM_TESTS`(스테이지·items·해법). 2회 같은 결과 + 아이템 없이 같은 입력과 결과가 다른지 → `[REPLAY] ITEMS deterministic= effect=`.
  - `scenes/tests/FlowRunner.gd` — 공통 주의점 5: 인벤토리 0이면 못 건다 → Stage 10 첫 클리어 보상 3개(두 번째 클리어는 보상 없음) → 걸고 실패 → R 뒤에도 걸림·개수 그대로 → 클리어 → 개수 감소·걸림 해제. 저장 확인.
- **접근 방법:**
  - 배율은 각 천체의 `get_gravity_accel`(행성·위성·블랙홀 3개 스크립트)이 아니라 **StageBase의 중력 합산 한 곳**에서 곱한다. 효과가 같고, 중력원 종류가 늘어도 빠지지 않는다. 천체를 고치지 않으니 등급 표(C10)와도 충돌하지 않는다.
  - 대상은 스테이지 루트 기준 **노드 경로 문자열**(예: `"Planet"`)로 저장한다. 씬을 다시 불러도(`R`) 같은 노드를 가리킨다. 대상은 `gravity_source` 그룹 노드만 된다.
  - 건 아이템은 디스크에 저장하지 않는다(GameState 메모리). 다른 스테이지로 가거나 선택 화면·메뉴로 나가면 지운다. 같은 스테이지 `R`/재시작은 유지.
  - 한 천체에 하나만: 같은 경로에 다시 걸면 바꾼다. 걸 수 있는 개수 = 인벤토리 − 이 스테이지에 이미 건 같은 아이템 수.
  - `replay_mode`에서는 GameState의 건 아이템을 읽지 않고 소모·보상도 없다. 아이템 테스트는 ReplayRunner가 `stage.items`를 직접 넣는다(해법 리플레이 10개는 항상 아이템 없음).
- **검증 방법:** checks, 헤드리스 ReplayRunner(10개 WIN + ITEMS 줄), 에디터 FlowRunner `ok=true`(새 항목 포함), 로그 에러 0, 스크린샷(아이템 건 Stage 10 리플레이 화면).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T19-items.png`(Stage 10, 행성 중력 약화 + 0.83초 추진 → 파랑 웜홀 WIN, 연료 56% 사용). 화면 표시(걸린 천체 강조)는 T20 몫이라 아직 없다.
- 배율 적용 위치: 천체 3종 `get_gravity_accel` 각각 → **StageBase 중력 합산 한 곳** → 중력원 종류가 늘어도 빠질 곳이 없고 등급 표(C10)를 건드리지 않는다.
- 건 아이템 보관: 디스크 저장 → **GameState 메모리(스테이지 하나)** → "그 판에 건 것"은 R 사이에만 살아 있으면 된다. 게임을 껐다 켜서 걸린 채로 시작하면 사람이 놓친다.
- 대상 식별: 노드 참조 → **루트 기준 경로 문자열** → R(씬 재로드) 뒤에도 같은 천체를 가리킨다.
- 배율 ×1.5 / ×0.5(PLAN 시작안 그대로): Stage 10에서 행성 약화 하나로 추진 0.67~0.83초 WIN이 생기고(원래 1.1~1.4초), 강화는 1.5초 이상이 WIN. "걸면 다른 길이 열린다"가 분명해서 그대로 둔다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. API — GameState: `item_count`, `item_mult`, `armed_items(id)`, `available_count(id,item)`, `arm_item(id,path,item)`, `disarm_item`, `clear_armed`, `set_item_count`(테스트). StageBase: `items`, `arm_item(path,item)`/`disarm_item(path)`(출발 전·중력원만, T20 UI가 부른다).
- **튜닝 값·수치:** `gravity_up` ×1.5, `gravity_down` ×0.5. 보상 `UNIT_REWARDS.stage10` = up 2·down 1. Stage 10 `[0,N]` 결과(헤드리스): 아이템 없음 76만 WIN / 행성 약화 40·50 WIN(별), 76~110 WIN(별 없음) / 행성 강화 90·110 WIN / 블랙홀 약화 = 아이템 없음과 같음(정답 경로가 영향권 밖).
- **아이템 테스트 리플레이:** `ReplayRunner.ITEM_TESTS` — Stage 10 `{"Planet":"gravity_down"}` `[0,50]`: base `FAIL(MAP_OUT)`, item `WIN` 290프레임 ×2 → `items_deterministic=true items_effect=true`.
- **공통 주의점 5(FlowRunner, 에디터):** 첫 클리어 보상 / 두 번째 클리어 보상 없음 / 준비 단계에서 걸기(골 거절·같은 아이템 초과 거절·해제) / 걸고 `[0,30]` MAP_OUT → 개수·걸림 유지, 출발 뒤 걸기 거절 / R 유지 / `[0,50]` WIN → down 1→0·up 2 그대로·해제·디스크 저장 / 0개 거절 / 선택 화면으로 나가면 해제. `[FLOW] DONE ok=true`.
- **스크린샷:** `docs/screenshots/T19-items.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(10개 WIN star, 결정성, IDLE 실패, ITEMS) · 회귀 ✓(FlowRunner)
- **알려진 한계·BACKLOG로 보낸 것:** Python 시뮬(`tools/stage_sim`)에는 아이템 배율이 없다(해법 탐색은 아이템 없이 하므로 필요할 때 넣는다). 아이템 화면·걸린 천체 표시는 T20.
