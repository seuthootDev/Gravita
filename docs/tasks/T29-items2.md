# T29. 단원 2 아이템: 중력 제거·역중력 🔍

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** `ITEMS`에 `gravity_off`(×0)·`gravity_invert`(×−1)를 넣고 Stage 15 첫 클리어 보상(제거 2·역중력 1). 펄서에도 걸린다. 아이템 바가 4종을 같은 자리에 담는다. 아이템 테스트 리플레이 2개, FlowRunner에 보상·걸기·소모, 스크린샷 자체 리뷰.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `ITEMS` 두 줄(+ 모든 줄에 짧은 이름 `short`·효과 `desc`), `UNIT_REWARDS.stage15`, `shown_items()` = 받은 적 있는 아이템(인벤토리에 키가 있음)만 표 순서로.
  - `scenes/objects/space_objects/Pulsar.gd` — `body_radius`(= `BodyClass.PULSAR.body`). 지금은 없어서 HUD가 블랙홀 반경(24)으로 링·클릭 판정을 그린다.
  - `scenes/ui/HUD.gd` — 버튼·숫자 키 = `shown_items()` 순서. 버튼이 3개 이상이면 **압축 버튼**(아이콘 + `키 ×개수`, 이름은 안내 줄에 "1 강화 · 2 약화 · 3 제거 · 4 역중력").
  - `assets/svg/ui/item_gravity_off.svg`, `item_gravity_invert.svg` (48×48, 새 에셋 → 에셋 선택 대기).
  - `scenes/tests/ReplayRunner.gd` — `ITEM_TESTS`에 제거(펄서) 1개·역중력 1개.
  - `scenes/tests/FlowRunner.gd` — Stage 15 클리어 보상 개수, Stage 11 준비 단계에서 키로 펄서에 제거 걸기·클릭으로 바꾸기(역중력), 배율 0/−1 확인, 클리어 소모.
- **접근 방법:**
  - 효과는 T19 배율 경로 그대로(StageBase 중력 합산 `_item_mult`). ×0·×−1도 곱셈 한 번이라 엔진 다른 곳은 바꾸지 않는다. 펄서는 이미 `gravity_source`라 그대로 걸린다(꺼진 동안은 0 × 배율 = 0).
  - 바 자리(출발 패널 위, x≈688~1128, y≈480~562)를 넓히지 않는다. Stage 11~15 배치 함정 기준이 이 자리다. 그래서 4종이면 이름을 버튼에서 빼고 안내 줄로 옮긴다.
  - "받은 적 있는 아이템만" 보여 Stage 10~14 사이 플레이어에게 아직 모르는 아이템(×0 버튼)을 보이지 않는다. 표 순서를 지키고 새 아이템은 뒤에 붙으므로 숫자 키 1·2는 늘 강화·약화다.
  - 색: 제거 = 회색 `#9AA4B2`(꺼짐), 역중력 = 분홍 `#FF6FD8`(링 색 체계 흰·파랑·남·보라, Goal 초록, 위험 빨강과 겹치지 않게).
- **검증 방법:** checks, 헤드리스 ReplayRunner(1~15 WIN + `items_effect=true`), 에디터 FlowRunner `ok=true`, 로그 에러 0, 스크린샷(4종 바 + 펄서·행성에 건 상태)을 직접 리뷰.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T29-items2.png`(Stage 11 펄서에 중력 제거, 선택 없음 — 4종 압축 바 + 이름 안내 줄), `docs/screenshots/T29-items2-select.png`(Stage 15 행성에 역중력 + 제거 선택·커서, 역중력 ×0 흐림). 테두리·겹침·글자 잘림 없음, 바는 T20 자리 그대로.
- 4종 바 모양: 버튼 4개에 이름 그대로(폭 ≈ 720, 출발 패널보다 넓어 Stage 11~15 배치 함정이 바뀜) / 2×2 줄(높이 +46, 같은 이유) / **압축 버튼(아이콘 + `키 ×개수`) + 안내 줄에 "1 강화 · 2 약화 · 3 제거 · 4 역중력"** → 자리를 넓히지 않고 이름과 숫자 키가 한 줄에서 짝지어진다. 고르면 안내 줄이 "중력 제거 (당김 없음)"처럼 효과를 말한다. 버튼 툴팁에도 이름.
- 어떤 아이템을 보이나: 표 전체(받지 않은 것도 ×0) / **받은 적 있는 것만** → Stage 10~14 사이에는 지금처럼 2개, 모르는 아이템을 미리 보이지 않는다. 표 순서를 지켜 숫자 키 1·2는 늘 강화·약화.
- 색: 제거 = 회색 `#9AA4B2`("꺼짐"), 역중력 = 분홍 `#FF6FD8` → 등급 링 색(흰·파랑·남·보라), Goal 초록, 위험 빨강, 강화 주황, 약화 하늘색과 모두 다르다.
- 아이콘: 역중력을 화살촉만으로 그리면 약화(바깥 화살촉)와 헷갈린다 → **대가 있는 화살표가 행성에서 뻗어 나감** + 분홍. 제거 = 끊긴 영향권 점선 + 사선(금지 표시).
- **첫 스크린샷에서 고친 것:** 제거를 건 펄서의 영향권 링이 그대로 밝게 맥동해 "아직 당긴다"로 보였다 → 제거가 걸리면 펄서는 늘 꺼짐 모양(흐린 점선), 행성·위성·블랙홀은 `GravityViz`를 25%로 흐린다(`ItemMark._show_gravity_removed`, 보이기 전용). 역중력은 세기가 같으니 영향권 링을 그대로 둔다(분홍 링 + 아이콘이 방향을 말한다).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로 + 위 "고친 것". `GameState.ITEMS`에 `short`·`desc` 열, `shown_items()`, `UNIT_REWARDS.stage15`. `HUD._item_keys`·`_item_compact`. `Pulsar.body_radius`(18)·`item_off`.
- **튜닝 값·수치:** `gravity_off` ×0, `gravity_invert` ×−1, 보상 제거 2·역중력 1. 압축 기준 = 보이는 아이템 3종 이상.
- **아이템 테스트 리플레이(헤드리스):** 11 펄서 제거 `[96,164]` L96 base WIN → item `FAIL(MAP_OUT)` 477, 12 행성 역중력 `[30,94]` → MAP_OUT 515, 14 펄서 역중력 `[140,218]` L140 → MAP_OUT 525, 2회 같음 → `items_deterministic=true items_effect=true`. "걸어야 WIN"인 입력은 거친 후보 58개(11·12·15, 바로 출발 후 추진 0~110프레임)에서 없었다 — 아이템이 길을 여는 예는 Stage 10 약화 하나.
- **FlowRunner(에디터):** Stage 15 첫 클리어 보상 제거 2·역중력 1 + `shown_items` / Stage 10 바 4버튼(키 1·2 = 강화·약화) / Stage 11: 키 3 → Tab → 3으로 펄서 제거(×0, 링 반경 18), 버튼 4 → 펄서 클릭으로 역중력 교체(×−1, 제거 2개로 돌아옴), 클리어 기록 때 역중력만 소모. `[FLOW] DONE ok=true`.
- **스크린샷:** `docs/screenshots/T29-items2.png`, `docs/screenshots/T29-items2-select.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~15 WIN, 별, IDLE 실패, ITEMS 4개, OBJ) · 회귀 ✓(FlowRunner)
- **알려진 한계·BACKLOG로 보낸 것:** Python 시뮬에 아이템 배율이 아직 없다(T19 BACKLOG 그대로). 아이콘 2개는 에셋 선택 대기. 새 SVG는 `reimport`로 `.import`가 안 생겨 `write_text`로 스캔시켰다(HANDOFF).
