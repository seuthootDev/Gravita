# T30. 능력 행성: 얼음·화염 + 특수 효과 + 열 게이지 🔍

> PLAN.md T30 + 설계 `docs/superpowers/specs/2026-12-04-units-2-3-design.md` "단원 3" 표가 원본 요구사항이다.

## 설계 (구현 전에 작성)
- **목표:** 얼음 행성(서리 영역 드래그)·화염 행성(열 영역 누적·냉각, 100% → `HEAT` 실패 + 폭발 연출) 프리팹, 능력 수치 한 표, 열 게이지 HUD(화염 행성 스테이지만), 특수 효과(보이기만), 시뮬 `sim12` = 엔진 프레임 일치, 테스트 씬 리플레이(얼음 감속·화염 폭발·빨리 통과 생존·능력 끄면 결과가 바뀜). 1~15 리플레이 그대로.
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — 능력 표: `FROST_MARGIN`·`ICE_DRAG`, `HEAT_MARGIN`·`HEAT_RATE`·`HEAT_COOL`. 영역 반경 = 등급 몸체 반경 + 여유(등급이 크면 영역도 크다).
  - `scenes/objects/planets/AbilityPlanet.gd` — `PlanetGravity.gd`를 상속(중력·충돌·등급 그대로). export `ability`(ICE/FIRE), 변수 `ability_on`(T36 능력 무효 아이템이 끈다). 그룹 `ability_planet`. `in_zone(pos)`. 특수 효과를 `_draw`로(서리 링 + 얼음 결정 / 일렁이는 열기 링 + 불씨), `sim_tick(t)`에서만 움직인다(규칙 6).
  - `Planet_Frost.tscn`·`Planet_Blaze.tscn` + 새 SVG `planets/frost.svg`·`planets/blaze.svg`(R_svg 112, 기존 ice·volcanic과 다른 그림) → 에셋 선택 대기.
  - `scenes/stages/StageBase.gd` — `ship_contact` 다음에 `_apply_abilities()`: 서리 영역 안(얼음 행성 하나라도)이면 `velocity *= 1 − ICE_DRAG·DT`(프레임당 한 번), 열 영역 안이면 `heat += HEAT_RATE·DT` 밖이면 `−HEAT_COOL·DT`(0~1). `heat >= 1` → 우주선 폭발 + `game_over("HEAT")`. 열은 스테이지에 하나(여러 화염 행성이 한 게이지를 공유).
  - `Ship_Player.gd` — `show_ability(frost, heat)`(선체 색: 서리 = 하늘빛 흰색, 열 = 붉게), `explode()`(선체 숨김 + 폭발 그림, 결과 뒤 연출이라 Tween).
  - `GameState.FAIL_TEXT` + ARCHITECTURE 표 — `HEAT` "과열로 폭발했습니다".
  - `scenes/ui/HUD.gd` — 화염 행성이 있으면 연료·정보 줄 아래 "열" 게이지 줄.
  - `tools/stage_sim/sim12.py` (= sim11 + 능력), `t30.py`(테스트 씬 배치를 시뮬로 돌려 프레임 출력).
  - `scenes/tests/objects/T30_Ice.tscn`·`T30_Fire.tscn` + `ReplayRunner.OBJECT_TESTS`(테스트별 `thrust`, `ability_off` 키 추가).
- **접근 방법:**
  - 드래그·열은 Area2D가 아니라 StageBase 루프 안 거리 판정(T23 `ship_contact`와 같은 이유: 시그널 지연 없이 시뮬과 같은 식). 순서: 중력 → `sim_step` → `ship_contact` → 능력(드래그는 다음 프레임 이동부터 영향) → 맵 밖.
  - `HEAT`는 `frame++` 전 판정 → 엔진 frames = 시뮬 fr − 1(MAP_OUT과 같음). 같은 프레임이면 HEAT가 맵 밖보다 먼저.
  - 영역은 우주선 **중심** 기준(Reach·선체 아님): 링이 그려진 곳 = 판정이 바뀌는 곳.
  - 특수 효과는 판정에 영향이 없고 `ability_on=false`면 그리지 않는다.
- **검증 방법:** checks.sh PASS. `t30.py` 결과·프레임 = ReplayRunner `OBJ` 줄. `objects_ok=true`, 1~15 `all_win=true` 등 DONE 줄 전부 true. 스크린샷: 얼음 영역 통과(선체 서리), 화염 영역(열 게이지·붉은 선체), 폭발 + 실패 패널.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (구현 뒤 작성)

## 구현 결과 (마감 시 작성)
- (마감 시 작성)
