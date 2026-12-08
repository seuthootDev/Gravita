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
- 스크린샷: `docs/screenshots/T56-items-prep.png`(Stage 9, 7종 + 우주선 아이템 둘 다 건 준비 단계), `docs/screenshots/T56-shield-break.png`(T56_Shield 테스트, 깨진 보호막으로 행성 가장자리 통과 중)
- 우주선 아이템 자리: (가) 아이템 바 안 위 줄 "SHIP" → 바가 46px 높아져 Stage 9 Goal (720,438)을 반쯤 가림(첫 스크린샷에서 발견) / (나) 출발 버튼 왼쪽 작은 패널 → 바 높이 그대로, 조작 안내(x<355)와도 안 겹침 → **(나)**. 버튼은 이름까지 보이는 큰 버튼(2개뿐), 걸리면 강조 테두리.
- 걸기 방식: 천체 아이템처럼 "고르고 클릭" / 누르면 바로 걸림·다시 누르면 해제 → **바로 걸림**(대상이 우주선 하나뿐이라 고르는 단계가 쓸모없다).
- 보호막 표시: 준비·비행 중 우주선 둘레 숨 쉬는 페리윙클 고리, 깨지는 순간 흰 번쩍임 + 조각 8개가 26프레임 동안 퍼짐, 통과(무적) 동안 흐린 고리 깜빡임. 통과 중 우주선이 행성 그림에 가려 "사라진" 것처럼 보여서 깨진 동안 우주선 z를 4로 올림(구름 z 5보다 아래).
- 연료 1.5배 표시: 연료 바 숫자(초)가 바로 늘어난다(Stage 9 1.10 → 1.65초). 따로 표시하지 않음.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `GameState.ITEMS` 표 끝에 `fuel_boost`·`shield`(`target: "ship"`), `is_ship_item`·`ship_key`(키 `"@id"`), `UNIT_REWARDS` 새 표(10/20/30), `RANDOM_REWARDS`·`reward_rng` 삭제. `StageBase`: `arm_ship_item`·`disarm_ship_item`·`has_ship_item`, `_apply_ship_items`(탱크), 보호막(`Shield` 상태·`_shield_absorbs`·`_update_shield`), export `item_solution_thrust`·`item_launch_frame`·`item_solution_items`. `Ship.show_shield` + `ShieldBubble.gd`. HUD 우주선 아이템 패널(`_prep_bottom`). ReplayRunner `<id> ITEM` 줄 + OBJ 6개, FlowRunner 보상 표·`_check_ship_items`. 아이콘 2종. `sim13.py`·`t56.py`, 테스트 씬 `T56_Fuel`·`T56_Shield`·`T56_BlackHole`.
- **튜닝 값·수치:** `FUEL_BOOST` 1.5, `SHIELD_GRACE` 30프레임(0.5초), 막는 사유 = PLANET·MOON·HAZARD·PULSAR 충돌.
- **시뮬 = 엔진 표(`t56.py` → ReplayRunner OBJ, 모두 일치):**

| 테스트 | 아이템 | 시뮬 fr | 엔진 결과 |
|---|---|---|---|
| fuel_base_falls_back | 없음 | 190 | PLANET_COLLISION 191 |
| fuel_boost_escapes | 연료 1.5배 | 348 | WIN 348 |
| shield_none_graze_crash | 없음 | 86 | PLANET_COLLISION 87 |
| shield_graze_pass | 보호막 (깨짐 85) | 166 | WIN 166 |
| shield_head_on_recrash | 보호막 (깨짐 58) | 191 | PLANET_COLLISION 192 |
| shield_black_hole | 보호막 | 99 | BLACK_HOLE 100 |
| fuel_planet_gravity_down | 행성 약화 | 179 | WIN 179 |
| graze_planet_gravity_off | 행성 제거 | 241 | MAP_OUT 240 |
| graze_planet_invert | 행성 역중력 | 205 | MAP_OUT 204 |
- 능력 무효는 기존 OBJ `mag_item_ability_off`(325)와 sim13 `item='ability_off'`(fr 326 → 325)가 일치.
- `sim13`은 아이템 없이 `t42`·`t30` 모든 경우가 `sim12`와 같은 결과·프레임(회귀 확인).
- **스크린샷:** `docs/screenshots/T56-items-prep.png`, `docs/screenshots/T56-shield-break.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~30 + 아이템 6 + OBJ 26, 헤드리스) · 회귀 ✓(FlowRunner ok=true 두 번)
- **알려진 한계·BACKLOG로 보낸 것:** 보호막 무적 경계(마지막 겹침 + 30)는 엔진 겹침 질의가 시뮬보다 한 프레임 늦어 경계에서 ±1프레임 다를 수 있다(테스트는 경계에서 멀다). 아이템 해법 형식은 있으나 쓰는 스테이지는 아직 없다(31~).
