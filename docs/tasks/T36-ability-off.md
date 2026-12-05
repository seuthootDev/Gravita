# T36. 능력 무효 아이템 🔍

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** `ITEMS`에 `ability_off`(능력 행성에만 걸림, 그 판 동안 능력·특수 효과 끔, 중력 그대로) + `UNIT_REWARDS.stage20 = {ability_off: 3}`. 아이템 테스트 리플레이(얼음·화염 각 1), FlowRunner에 Stage 20 보상·걸기, 스크린샷 자체 리뷰.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `ITEMS.ability_off`(`mult` 1.0, `target: "ability"`, 이름 "능력 무효"·short "무효"·desc "얼음·화염 능력 끔"), `UNIT_REWARDS.stage20`, `item_fits(item, node)`(대상 규칙 한 곳).
  - `scenes/stages/StageBase.gd` — `arm_item`이 `item_fits`로 대상 확인, `_rebuild_item_mult`가 능력 행성의 `ability_on`을 다시 맞춘다(모두 켬 → `ability_off` 걸린 것만 끔).
  - `scenes/ui/HUD.gd` — 대상이 아니면 "능력 무효: 얼음·화염 행성에만 걸 수 있습니다"(지금은 "남은 개수가 없습니다"로 잘못 나옴).
  - `assets/svg/ui/item_ability_off.svg` (48×48, 새 에셋 → 에셋 선택 대기).
  - `scenes/tests/ReplayRunner.gd` — `ITEM_TESTS`에 Stage 20 두 줄. `scenes/tests/FlowRunner.gd` — 보상 3개, Stage 20에서 걸기(일반 아님 거절)·효과·소모.
- **접근 방법:**
  - 배율 경로를 타지 않는다(`mult` 1.0 = 중력 그대로). 효과는 `AbilityPlanet.ability_on`(T30이 이미 판정·특수 효과를 함께 끄게 만들어 둠)을 StageBase가 `items`에서 다시 계산해 정한다 → 걸기·해제·R·리플레이(`stage.items`) 모두 한 길.
  - 대상 규칙: 아이템 표의 `target`(없으면 모든 중력원, `"ability"`면 `is_ice`가 있는 노드). 스테이지·HUD 둘 다 `GameState.item_fits`만 본다.
  - 열 게이지는 그대로 둔다(화염에 걸면 0%에 머물러 "열이 안 쌓인다"가 보인다).
  - 색: 라임 `#B8F04A` — 강화 주황·약화 하늘·제거 회색·역중력 분홍·Goal 민트·위험 빨강·등급 링과 겹치지 않음.
  - 5종 바: 압축 버튼 5개가 바 자리(x≈688~1128)에 들어가는지 스크린샷으로 본다. 넘치면 버튼 여백을 줄인다.
- **아이템 테스트(시뮬 `sim12`, Stage 20, L30):** 얼음 무효 = 기본 해법 `[39,87]` WIN → MAP_OUT(258). 화염 무효 = 늦게 밀기 `[178,224]` HEAT(시뮬 207, 엔진 206) → WIN(시뮬 332) — 무효가 길을 여는 예(이웃 A 177~180도 같음).
- **검증 방법:** checks, 헤드리스 ReplayRunner(1~20 WIN + `items_effect=true`), 에디터 FlowRunner `ok=true`, 로그 에러 0, 스크린샷(5종 바 + 얼음·화염에 건 상태)을 직접 리뷰.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)
