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
- 스크린샷:
- 검토한 대안 → 추천안 → 이유:

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:** `docs/screenshots/T19-items.png`
- **DoD:** 검사 · 실행 · 스크린샷 · 리플레이 · 회귀
- **알려진 한계·BACKLOG로 보낸 것:**
