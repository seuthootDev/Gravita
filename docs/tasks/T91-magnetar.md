# T91. 마그네타(SGR) 🔍

> PLAN.md T91 + 아이디어 문서 `docs/superpowers/specs/2026-12-09-stage51-60-ideas.md` 1절이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** `AbilityPlanet` 능력 MAGNETAR(중력·충돌·등급 그대로). 좁고 센 자기장(꺾임) + 주기 SGR 폭발 링(위험). 테스트 씬 리플레이(꺾임 방향 둘·링 실패·링 사이 통과·능력 무효·보호막·중력 아이템은 중력만 + 피날레 회전), 시뮬 = 엔진, 스크린샷 자체 리뷰, 리플레이 1~50 + objects 그대로.
- **동작(수치는 `BodyClass` 마그네타 표 한 곳, 시뮬 `sim20.py` 상단과 같게):**
  - **자기장:** 영역 = 중심 거리 < 몸체 + `MGR_MARGIN` 60(시작안 40은 최대 꺾임 65~75°·±20px 차 최대 33° → 60으로: 최대 87~107°, ±20px 차 ≤ 20°, 표는 구현 결과). 안이면 속도를 `spin × MGR_TURN`(3.5 rad/s) × DT 돌린다(자기장 행성 `MAG_TURN` 1.2와 같은 자리 `_apply_abilities`, 각을 더함). 식 = `(turn × MAG_TURN + mturn × MGR_TURN) × DT`(turn·mturn = spin 정수 합) — 마그네타가 없으면 예전과 비트까지 같다.
  - **SGR 링:** 주기 `SGR_PERIOD_F` 300(5초), 위상 export `sgr_phase`(초): 나이 `k = (f + round(phase·60)) % 300`, 반경 `R(k) = 몸체 + k × SGR_STEP`(5 px/프레임 = 300 px/s), 살아 있음 = `R(k) < 영향권`. 판정(적분 뒤 = 자이언트 자리 `_apply_hazards`, 우주선 중심): `s1 = d(끝 위치) − R(k)`, `s0 = d(프레임 시작 위치) − R(k−1)` → `|s1| ≤ SGR_HALF_W`(8) 또는 (k ≥ 1이고 s0·s1 < 0, 링이 한 프레임에 우주선을 넘어감) = 실패 `SGR`. 보호막이 막는다(`SHIELD_BLOCKS`, 겹친 동안 무적 연장). 예고 = 터지기 `SGR_WARN_F` 60(1초) 전부터 몸체 둘레가 흰-자홍으로 부풀어 오름.
  - 능력 무효 = 자기장·링 둘 다 꺼짐(중력 그대로). 중력 아이템 = 중력만. 은하수 길 위 프레임은 회전 없음(기존 규칙), 링은 위험물처럼 그대로.
- **피날레(T89):** `_finale_ride_step`이 접촉 다음에 자기장 회전(자기장 행성·마그네타만, 서리·열·구름·지자기는 뺌)을 한다(`_mag_turn_rate(pos)` 공용). 피날레 중 SGR 링은 실패 아님(`_apply_hazards`를 안 돌림). 마그네타를 `FinaleZone.boosters`로 쓰면 퍼즐 중 그룹(중력·능력)에서 빠져 회전·링 모두 꺼지고 진입 순간 켜진다(기존 `arm_jets` 그대로). 시뮬 `lay['fin']`에도 같은 회전 + 마그네타 부스터(`ab='magnetar'`).
- **자기장 영역 겹침 검사:** `checks.sh` C13 = `tools/mag_overlap.py`(스테이지 씬의 `Planet_Magnet`·`Planet_Magnetar` 인스턴스 영역 원(몸체 + 90 / + 60)이 겹치면 실패, 마그네타 셋 이상이면 실패).
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — 마그네타 표(`MGR_MARGIN`·`MGR_TURN`·`SGR_*`).
  - `scenes/objects/planets/AbilityPlanet.gd` — `Ability.MAGNETAR`(9), export `sgr_phase`, `is_magnetar`·`sgr_age`·`sgr_radius`·`sgr_hits`, `in_zone`·`zone_radius`, 그림 `_draw_magnetar`(촘촘한 흰 자기력선이 spin 방향으로 흐름 + 링 두세 겹 + 예고).
  - `scenes/stages/StageBase.gd` — `_apply_abilities` 마그네타 회전, `_mag_turn_rate`, `_finale_ride_step` 회전, `_apply_hazards`·`_update_shield` 링, `SHIELD_BLOCKS` `SGR`, `_frame_pos`.
  - `scenes/core/GameState.gd` `FAIL_TEXT["SGR"]`.
  - 프리팹 `Planet_Magnetar.tscn` + 새 SVG `assets/svg/planets/magnetar.svg`(→ 에셋 선택 대기), `AssetPreview`.
  - `tools/stage_sim/sim20.py`(= sim19 + `ab='magnetar'`(+ `spin`·`phase`), 출력 `mgr_f`(영역 프레임)) + `t91.py`(테스트 표 + 꺾임 각 ±20px 표).
  - `scenes/tests/objects/T91_Magnetar.tscn`·`T91_Ring.tscn`·`T91_FinaleMag.tscn` + `ReplayRunner.OBJECT_TESTS`.
  - `loop/checks.sh` C13 + `tools/mag_overlap.py`.
- **접근 방법:** 기존 틀 재사용 — 자기장 = 자기장 행성 회전(세기·여유만), 링 = FRB 파면(프레임 정수 반경) + 자이언트 위험 자리. 판정은 모두 우주선 중심 + 프레임 정수라 엔진·시뮬이 같은 식.
- **검증 방법:** checks PASS, `t91.py` = ReplayRunner OBJ(결과·프레임), objects_ok=true, 리플레이 1~50 true. 꺾임 각 표(진입 ±20px → 차이 ≤ 25°). 스크린샷: 마그네타(평소·예고·링), 꺾이는 우주선.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)

## 구현 결과 (마감 시 작성)
