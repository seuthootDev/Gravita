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
- 스크린샷: `docs/screenshots/T91-magnetar.png`(대표: 프레임 135 — 가운데 마그네타 영역 안에서 위로 꺾이는 우주선 + 전기 불꽃, 오른쪽 위 SGR 링 퍼지는 중, 왼쪽 아래 예고), `T91-magnetar-warn.png`(프레임 118 — 오른쪽 위 예고가 거의 다 부풂). 임시 진열 씬(`_tmp`, 지움, 마그네타 넷·위상 0/1/2/3초)을 프레임 고정 일시정지로 찍었다.
- 영역 크기: 시작안 + 40 / **+ 60** → 추천: 뒤. +40은 최대 꺾임 64~77°로 "80~100° 꺾임"에 못 미쳤고 ±20px 차가 최대 33°였다. +60은 최대 87~107°, ±20px 차 ≤ 20°(아래 표). 자기장 행성(+ 90)보다는 여전히 좁다.
- 영역 그림 색: 자기장 행성 노랑 재사용 / **흰-연보라** → 추천: 뒤. 같은 "회전" 문법(화살촉 호)이지만 세기가 다르다는 걸 색으로 가른다. 호 세 겹을 촘촘히, 안쪽일수록 빨리 돌려 "센" 느낌.
- 링 색: 아쿠아마린(FRB와 같음) / **흰-자홍** → 추천: 뒤. FRB 파면 = 밀어 줌(버프), SGR 링 = 죽임 — 같은 "퍼지는 원"이라 색으로 반드시 갈라야 한다. 링 판정 폭(± 8)을 굵은 반투명 띠로 그려 닿는 범위가 보인다.
- 예고: 링 미리보기 점선 / **몸체 둘레가 흰-자홍으로 부풀어 오름**(아이디어 문서 그대로) → 추천: 뒤. 신호 하나, 몸체에 붙어 있어 "어느 마그네타가 곧 터지나"가 바로 보인다.
- 몸체 SVG: 테두리·헤일로 없음, 24px 축소에도 흰 핵 + 자홍 극으로 읽힘. 자기장 행성(남색 + 붉은/파란 극 + 노란 선)과 구별된다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `AbilityPlanet` MAGNETAR(9, export `sgr_phase`, `is_magnetar`·`sgr_age`·`sgr_radius`·`sgr_hits`, `_draw_magnetar`), `BodyClass` 마그네타 표, `StageBase`(`_rotate_ship` 공용 회전, `_finale_mag_turn`, `_apply_hazards`·`_update_shield` 링, `SHIELD_BLOCKS` `SGR`, `_frame_pos`, 테스트용 `mgr_frames`), `FAIL_TEXT["SGR"]`, 프리팹 `Planet_Magnetar`(기본 Small) + `magnetar.svg`, `AssetPreview`, `sim20.py`·`t91.py`·`t91bend.py`, 테스트 씬 3 + OBJ 11줄(키 `mgrf`·`arrived`), `checks.sh` C13 + `tools/mag_overlap.py`.
- **튜닝 값·수치:** 영역 몸체 + 60(Small 100, Medium 110), 회전 3.5 rad/s(프레임당 3.34°, 90° ≈ 27프레임 = 0.45초). 링 300프레임 주기, 5 px/프레임, 판정 ± 8, Small은 32프레임·Medium 38프레임 산다, 예고 60.
- **꺾임 각(`t91bend.py 60 3.5`, 바깥으로 꺾이는 쪽, 링 끔):** Small v300 진입 높이별 꺾임 −100:33° −90:43° −80:50° −70:60° −60:67° −50:70° −40:77° −30:80°. 최대 꺾임 Small 87~107°·Medium 94~100°(v 200~400), 최대의 60% 이상 칸에서 ±20px 차 ≤ 20°. **행성 쪽으로 꺾이는 돌기는 거의 다 충돌**(영역이 몸체에 붙어 있음) 또는 감겨 도는 바늘(±20px 차 30~57°) — 스테이지는 "바깥으로 꺾이는" 쪽을 정답 길로, 반대 돌기는 실패 길로 쓴다.
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** mgr_ccw_bend WIN 163(mgrf 22) · mgr_cw_crash 충돌 131(mgrf 엔진 10 = 시뮬 9 + 1, 몸 충돌이 한 프레임 늦음) · mgr_ability_off 충돌 134 · mgr_gravity_up WIN 169(꺾임은 그대로) · mgr_gravity_off 맵 밖 226 · sgr_between WIN 270 · sgr_hit SGR 316 · sgr_shield·sgr_ability_off WIN 390 · fin_mag_arrive 진입 72 도착 · fin_mag_flip 진입 72 못 닿음. `objects_ok=true`(92줄).
- **시뮬 피날레 진입 순서 고침:** sim20은 진입 판정을 적분(+ 길) 바로 뒤, 접촉·능력보다 먼저 한다(엔진과 같음). Stage 50 `t89` 별 나이가 91 → 92로 엔진과 같아졌다(나머지 그대로). sim19는 그대로 둠.
- **리플레이 1~50:** 헤드리스 5병렬, DONE 50줄 전부 true.
- **스크린샷:** `docs/screenshots/T91-magnetar.png`, `docs/screenshots/T91-magnetar-warn.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~50 + OBJ) · 회귀 ✓(ReplayRunner. FlowRunner는 흐름·HUD 변경이 없어 돌리지 않음)
- **알려진 한계·BACKLOG:** 링 판정은 우주선 중심(관대함). 피날레 ride는 지자기 폭풍 회전을 돌리지 않는다(PLAN대로 자기장 행성·마그네타만). 마그네타 부스터는 퍼즐 중 그룹에서 빠져 링·영역 그림만 보이고 효과 없음(블루 부스터와 같은 방식). 에디터 로그에 SVG 첫 기록 순간 `loop_sync`의 `magnetar.svg` 불러오기 실패 줄 하나(import 전, 지금은 정상).
