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
- 스크린샷: `docs/screenshots/T58-sun-flare.png`(대표: 플레어 중 코로나 경계 직전), `T58-sprite.png`(부채꼴 안 급유·열 18%), `T58-storm.png`(공전 폭풍이 근점 길목에), 고정 폭풍 + 보호막 직전(저장 안 함), AssetPreview(새 SVG 3종).
- 코로나 빛: 반투명 원 6겹 → 갈색 띠(계단)가 보였다 → **얇은 원 16겹(α 0.035)** → 부드럽게 옅어진다. 경계 링 = 판정 반경(잔잔할 때 노랑, 플레어 때 주황·굵게) → "링에 닿으면 탄다"가 한 선으로 읽힌다.
- 플레어 고리: 몸체 밖 작은 호 9개(+ 굵은 겹선)는 글자 모양(ε)처럼 보였다 → **몸체 표면에서 솟는 큰 반원 7개(발 0.5 rad, 높이 = 코로나 두께 80%)** → 홍염으로 읽힌다. 고리는 코로나 안에만 있어 판정 경계를 흐리지 않는다.
- 요정 영역: 링만 / **부채꼴 면(α 0.08) + 테두리 + 번개 7가닥(0.1초 칸마다 모양·깜빡임)** → 영역 모양(한쪽만 위험·급유)이 바로 보인다. 위쪽 헤일로는 "붉은 행성" 인상만 준다. 우주선이 붉어지고(열) HUD 연료가 오르는 것으로 급유를 안다 — 우주선 쪽 급유 표시는 넣지 않았다(HUD로 충분, 스테이지에서 다시 본다).
- 폭풍: 분홍 나선 팔 3 + 보라 원판 + 밝은 핵, 스프라이트가 돌고(−2.4 rad/s) 바깥 분홍 점선 링. 소행성보다 크고 "소용돌이"로 읽힌다. 원판이 어두워 행성처럼 보일 위험은 나선 팔이 막는다.
- 태양 그림은 화염 행성(주황)과 색이 가깝지만 태양은 늘 훨씬 크고(몸체 80 vs 40~62) 코로나 링이 있어 헷갈리지 않는다.
- 판정: 코로나 = 선체 축 거리 < 반경(선체가 5px 파고들어야 실패, 관대). 폭풍 = 그림 × 0.85(다른 장애물과 같음).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `BodyClass`(SUN·코로나·요정 값), `Sun.gd/.tscn`(+ 자식 GravityViz), `AbilityPlanet` SPRITE(`fan_dir_deg`·`is_sprite`·`is_hot`·`fan_inner`·`_draw_sprite`), `Planet_Sprite.tscn`, `PlasmaStorm.gd/.tscn`, `StageBase`(`_apply_hazards`, 요정 급유·열, `sprite_frames`, 보호막 CORONA·STORM + 코로나 겹침 무적), `GameState.FAIL_TEXT` 2줄, SVG 3종, `sim14.py`·`t58.py`, 테스트 씬 4개 + OBJ 14줄, AssetPreview.
- **튜닝 값·수치:** 태양 body 80 · 영향권 340 · 세기 16e6(최대 가속 4440), 코로나 100(잔잔)~150(플레어), 램프 12프레임, 기본 주기 4초·켜짐 1.2초. 요정 영역 = 몸체+30 ~ 영향권, ±40°, 급유 0.25초/초(상한 탱크), 열 0.48/초(화염 0.6의 0.8배). 폭풍 반경은 스테이지(테스트 36·40).
- **엔진 = 시뮬(헤드리스 OBJ, 두 번 같음):** 태양 잔잔 WIN 174 · 플레어 CORONA 257 · 보호막 WIN 334 · 플레어 끔 WIN 334 · 약화 MAP_OUT 272 / 요정 급유 WIN 281 · 능력 무효 MAP_OUT 524 · 머묾 HEAT 501 · 머묾 능력 끔 TIMEOUT / 폭풍 공전 STORM 105 · 3초 뒤 WIN 378 · 고정 STORM 101 · 보호막 WIN 204 · 없앰 WIN 204. 기존 OBJ 26줄 그대로 `objects_ok=true`. sim14는 t56·t42 배치에서 sim13·sim12와 같은 결과.
- **리플레이 1~30:** 스테이지별 헤드리스 30번, DONE 줄 전부 true.
- **스크린샷:** `docs/screenshots/T58-sun-flare.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~30 + OBJ 40) · 회귀 ✓(ReplayRunner. FlowRunner는 흐름·HUD 변경이 없어 돌리지 않음 — 1~30에는 새 오브젝트가 없다)
- **알려진 한계·BACKLOG:** 능력 무효가 요정 급유까지 끈다(아이템이 손해가 될 수 있는 첫 사례 — Stage 32·34 문서에 적을 것). 요정 급유량은 연료 1.5배여도 0.25초/초(상한만 늘어남). 코로나 플레어 신호("줄어들면 출발")와 출발 창은 Stage 31(T59)에서 맞춘다.
