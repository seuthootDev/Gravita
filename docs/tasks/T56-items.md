# T56. 아이템 개편: 우주선 아이템 2종 + 시뮬 아이템 + 보상 표 🔍

> PLAN.md "T56"이 원본 요구사항이다. 설계 근거 `docs/superpowers/specs/2026-12-08-units-6-7-items-design.md` 1절.

## 설계 (구현 전에 작성)
- **목표:** 우주선에 거는 아이템 `fuel_boost`(탱크 ×1.5)·`shield`(첫 몸체 충돌 통과) + 보상 표 개편 + 시뮬 `sim13`(천체 아이템 5종 + 우주선 2종) = 엔진 일치 + 리플레이 아이템 지정.
- **변경할 파일:**
  - `GameState.gd` — `ITEMS`에 2종(`target: "ship"`, 표 끝에 붙여 기존 숫자 키 유지), `SHIP_KEY_PREFIX "@"`(건 아이템 사전에서 우주선 아이템 키 = `"@" + id`, 노드 경로와 안 겹침), `UNIT_REWARDS` 새 표, `RANDOM_REWARDS` 삭제.
  - `StageBase.gd` — 우주선 아이템 적용(`_apply_ship_items`: 연료 = `fuel_seconds × FUEL_BOOST`), 보호막 상태(READY → BROKEN → 끝), `game_over`에서 막기, `arm_ship_item/disarm_ship_item`, export `item_solution_thrust`·`item_launch_frame`·`item_solution_items`(아이템 해법, 선택).
  - `Ship_Player.gd` + 새 `ShieldBubble.gd` — 보호막 고리(준비·비행), 깨짐 조각·무적 깜빡임(frame 기준).
  - `HUD.gd` — 아이템 바에 우주선 아이템 줄(“SHIP”), 버튼·숫자 키 = 바로 걸기/해제(천체 클릭 없음).
  - `ReplayRunner.gd` — 아이템 해법 줄 `<id> ITEM`, 새 OBJECT_TESTS. `FlowRunner.gd` — 새 보상 표·우주선 아이템 검사.
  - `assets/svg/ui/item_fuel_boost.svg`, `item_shield.svg` — 새 아이콘(에셋 선택 대기).
  - `tools/stage_sim/sim13.py`(= sim12 + 아이템), `t56.py`(테스트 배치 시뮬 표), 테스트 씬 `scenes/tests/objects/T56_*.tscn`.
- **접근 방법:**
  - 보호막이 막는 것 = 사유 `PLANET_COLLISION`·`MOON_COLLISION`·`HAZARD`·`PULSAR_COLLISION`. 블랙홀·맵 밖·HEAT는 막지 않는다.
  - 통과 방식: 첫 막는 충돌에서 깨지고(BROKEN), 그 뒤 막는 위험물과 **겹쳐 있는 동안** + 마지막 겹침 뒤 `SHIELD_GRACE`(30프레임 = 0.5초)는 막는 충돌을 무시한다. 그 뒤 새로 들어가면 실패. 겹침은 Area2D `overlaps_body`(엔진)·선체 캡슐 거리(시뮬)로 본다.
  - 아이템 저장·소모 규칙은 기존과 같다(메모리에 걸고, 클리어 순간 소모). 우주선 아이템도 `_armed`/`stage.items` 한 사전에 `"@fuel_boost"`처럼 넣어 R 유지·소모·해제 코드를 그대로 쓴다.
  - 보상: 10 연료 1.5배 2, 20 보호막 2, 30 기존 5종 각 1, 15·25 없음. 35·40은 T63·T70.
- **검증 방법:** ReplayRunner `objects_ok`(새 테스트: 연료 1.5배 WIN·기본 실패 / 보호막 스침 WIN·없으면 충돌 / 정면 = 다시 끌려와 실패 / 블랙홀 못 막음), 시뮬 `t56.py` 결과·프레임 = 엔진, 리플레이 1~30 그대로, FlowRunner ok=true, 아이템 바·보호막 스크린샷.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)
