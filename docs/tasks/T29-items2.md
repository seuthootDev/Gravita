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
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)
