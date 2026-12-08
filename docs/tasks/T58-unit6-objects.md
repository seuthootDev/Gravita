# T58. 단원 6 오브젝트: 태양·붉은 요정 행성·플라즈마 폭풍 🔍

> PLAN.md T58 + 아이디어 문서 `docs/superpowers/specs/2026-12-08-stage31-40-ideas.md` 1~3절이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 태양(새 등급 `SUN` + 숨 쉬는 코로나, 닿으면 실패), 붉은 요정 행성(아래 부채꼴 영역 = 급유 + 열), 플라즈마 폭풍(원형 위험물, 행성 공전 또는 고정) 프리팹 + 특수 효과. 시뮬 `sim14` = 엔진 프레임 일치(테스트 씬 리플레이), 보호막이 코로나·폭풍을 막음, 능력 무효가 요정(급유까지)을 끔. 리플레이 1~30 그대로.
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — `SUN` 한 줄(body 80 · 영향권 340 · 세기 16e6 · min 60 → 최대 가속 4440, 링 남보라) + 코로나 `CORONA_CALM` 20 / `CORONA_FLARE` 70(몸체 + 여유) / `FLARE_RAMP` 12프레임. 요정 `SPRITE_MARGIN` 30 · `SPRITE_HALF_ANGLE` 40° · `SPRITE_FUEL` 0.25초/초 · `SPRITE_HEAT` 0.8(× HEAT_RATE).
  - `scenes/objects/space_objects/Sun.gd` + `Sun.tscn`(Node2D, `gravity_source` + `sim_mover` + 그룹 `sun`) — export `flare_period_seconds` 4 · `flare_on_seconds` 1.2 · `phase_seconds` 0(펄서처럼 프레임 정수 판단). `corona_radius_at(frame)`, `corona_hits(ship)`. 코로나·플레어 호는 `_draw`.
  - `scenes/objects/planets/AbilityPlanet.gd` — `Ability.SPRITE` + export `fan_dir_deg`(90 = 화면 아래). 영역 = 몸체 + 30 ~ 영향권, 방향 ±40°. `is_sprite()`·`is_hot()`. 특수 효과 `_draw_sprite`(부채꼴 + 깜빡이는 붉은 번개 + 위쪽 헤일로). 프리팹 `Planet_Sprite.tscn`.
  - `scenes/objects/space_objects/PlasmaStorm.gd`(= `DriftObstacle` 상속, export `radius`) + `PlasmaStorm.tscn`(자식 Hazard `STORM`). 고정 = `drift_velocity` 0, 공전 = `use_orbit`.
  - `scenes/stages/StageBase.gd` — `_apply_abilities`: 요정 영역 = 연료 += 0.25·DT(상한 탱크) + 열 0.8배(화염과 같은 게이지, 화염 영역이 겹치면 화염 값). `_apply_hazards`(능력 다음, 맵 밖 전): 코로나에 닿으면 `game_over("CORONA")`. 보호막 `SHIELD_BLOCKS`에 `CORONA`·`STORM`, `_update_shield`가 코로나 겹침도 본다. `has_heat_planet` = `is_hot`.
  - `scenes/core/GameState.gd` `FAIL_TEXT` + ARCHITECTURE 표 — `CORONA` "태양 코로나에 타 버렸습니다", `STORM` "플라즈마 폭풍에 휩쓸렸습니다".
  - SVG 3종 `space/sun.svg`·`planets/sprite.svg`·`space/plasma_storm.svg` → 에셋 선택 대기. AssetPreview에 추가.
  - `tools/stage_sim/sim14.py`(= sim13 + `sun`·`ab='sprite'`·`storm`) + `t58.py`(테스트 배치 결과·프레임).
  - `scenes/tests/objects/T58_Sun.tscn`·`T58_Sprite.tscn`·`T58_Storm.tscn` + `ReplayRunner.OBJECT_TESTS`.
- **접근 방법:**
  - 코로나는 반경이 프레임마다 바뀐다 → Area2D 대신 StageBase 루프 안 기하 판정(T23·T30과 같은 이유: 시그널 지연 없이 시뮬과 같은 식). 판정 = 선체 캡슐 축과 태양 중심 거리 < 코로나 반경(선체 반지름 5만큼 파고들어야 실패 — 관대한 판정). `frame++` 전이라 엔진 frames = 시뮬 fr − 1(HEAT·MAP_OUT과 같음). 코로나가 늘 몸체를 덮으므로 몸체 충돌은 따로 없다.
  - 플레어: `k = posmod(frame + phase, period)`, `k < on`이면 `s = clamp(min(k, on − k) / RAMP, 0, 1)`, 반경 = 몸체 + 20 + 50·s. 부풀고 가라앉는 12프레임이 보이는 신호(타이밍 기준 "코로나가 줄어들면 출발").
  - 요정 급유는 화염 열과 한 게이지를 쓴다(아이디어 2절). 급유량은 초 단위 고정(연료 1.5배여도 0.25초/초, 상한만 늘린 탱크).
  - 폭풍 = 소행성과 같은 Area 위험물(엔진 = 시뮬 fr + 1), 반경만 export(충돌 = 그림 × 0.85). 중력 없음 → 아이템 대상 아님(보호막만).
- **검증 방법:** checks PASS. `t58.py` 결과·프레임 = ReplayRunner OBJ 줄(코로나 플레어 실패 / 가라앉을 때 통과 / 보호막 통과, 요정 급유 WIN / 능력 무효 연료 부족 실패 / 머물면 HEAT, 폭풍 공전 실패·늦게 출발 통과, 고정 폭풍 실패·보호막 통과). 기존 OBJ 줄 그대로 `objects_ok=true`. 1~30 DONE 줄 전부 true. 스크린샷: 태양 플레어, 요정 영역 안(열·연료), 폭풍.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (마감 시)

## 구현 결과 (마감 시 작성)
- (마감 시)
