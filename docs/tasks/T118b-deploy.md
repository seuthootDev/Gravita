# T118b. 기믹 설치탄 (76~80용) 🔍

> PLAN.md T118b + 스펙 `docs/superpowers/specs/2026-12-12-stage61-80-ideas.md` 1·2절이 원본 요구사항이다. T110a·T118a와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 적 무기 하나 — 노랑 경고 탄이 정해진 선 끝(착탄 점, 점선 원)에 닿으면 기존 기믹(중력 없는 것만: 자기장 영역·바람 띠·플라즈마 폭풍)을 `DEPLOY_F` 240f(4초) 켠다. 프레임 정수, 시뮬 sim31 = 엔진, 테스트 씬 리플레이, 새 SVG 추천안 + ASSETS "사람 선택 대기(나중에)", GIMMICKS "구현됨", 리플레이 1~75 + objects 그대로.
- **포대(`Turret.gd` kind 5 `DEPLOY`, 프리팹 `Turret_Deploy.tscn`):** 봉인탄과 같은 탄(예고 30f, 260 px/s, 사거리 = `reach` = 착탄 점). 우주선에 무해(`shell_hits` false — 중력건과 같음, 판정은 "설치된 기믹"만). 착탄 나이 h = `gun_hit_age()`(같은 식). 켜짐 = `ability_on` 이고 피날레 아님이고 `posmod(나이 − h, period) < DEPLOY_F`(주기 그림 그대로라 프레임 0에도 이어짐, period ≥ 240 경고/assert). 능력 무효 = 안 쏨·설치 없음. 몸체 = HAZARD(다른 포대와 같음).
- **설치될 기믹 = 포대의 자식 노드 `Payload`**(기존 `WindBelt`·`GeoStorm`·`PlasmaStorm` 인스턴스, 씬에 그대로 둠). 포대 `_enter_tree`(자식 `_ready` 전)와 에디터 setter가 `Payload.position = aim × reach`(착탄 점)로 옮긴다. 자식은 부모가 `is_deployer()`면:
  - 아이템 대상 그룹에 안 들어감(아이템은 포대에 건다 — 능력 무효 = 포대 침묵).
  - `sim_tick`에서 `_dep_on = parent.deploy_on(frame)`, `visible = _dep_on`(꺼진 동안 안 보임 — 예고는 포대가 그림).
  - 바람 띠 `in_zone` / 지자기 `in_zone`이 `_dep_on`도 본다. 폭풍은 `Hazard/CollisionShape2D.disabled = not _dep_on`(Area 판정 그대로, 보호막·사유 STORM 그대로).
  - **자기장 영역** = `GeoStorm` + 새 export `steady_spin`(0 = 원래 뒤집힘, ±1 = 고정 방향, 남은 초 점 안 그림). 자기장 행성 영역과 같은 회전(`MAG_TURN`)·중력 없음.
- **피날레:** 포대 `deploy_on`이 스테이지 `finale_active`를 직접 본다(바람·자기장 = 그 판정 순간 값). 폭풍 Area는 프레임 시작 `sim_tick` 값(시뮬은 프레임 시작 `infin`으로 같은 식). StageBase는 바꾸지 않는다(바람·지자기는 `in_zone`, 폭풍은 Area를 그대로 탄다) — 그래서 설계 초안의 `deploy_frames`·`dep_f` 카운터는 만들지 않음(OBJ는 결과·프레임으로 증명, 기존 `wind_f`·`geo_f`가 설치 기믹도 셈).
- **그림(`_draw`, sim_tick만):** 늘 = 옅은 노랑 정해진 선 점선 + 착탄 점선 원(반경 = 기믹 크기, 띠는 짧은 변/2) + 원 안 설치될 기믹 아이콘(코드 그림: 자기장 = 회전 화살 호, 바람 = 화살촉 셋, 폭풍 = 분홍 소용돌이). 예고 = 포구 반짝임. 탄 = 노랑 탄 + 검은 ! 띠 + 꼬리. 켜진 동안 = 기믹 자체 그림 + 착탄 원 둘레 **줄어드는 노랑 테두리**(남은 시간 호). 꺼지기 직전 30f 깜빡.
- **SVG:** 몸체 `assets/svg/space/turret_deploy.svg`(노랑 포구 포대, 후보 2개 `_candidates/`에서 비교 → 추천안 적용, ASSETS 줄).
- **시뮬 sim31** = sim30 + turret kind `'deploy'`(`dep` = dict(kind 'mag'|'wind'|'storm', mag: `r`·`spin`, wind: `size`·`ang`·`acc`, storm: `r`)). 켜짐 마스크 ON[f](파이썬에서 미리) → 바람 = `WBon[j, f]`, 자기장 = 지자기 줄(고정 방향) + `GEOon[j, f]`, 폭풍 = 꺼진 프레임 자리를 멀리(1e9) + `STdep[j]`면 프레임 시작 `infin`에 없음. 바람·자기장도 `infin`이면 없음. 출력 `dep_f`(켜진 기믹 안에 있던 평소 프레임 — 엔진 `deploy_frames`). 새 것이 없으면 sim30과 비트까지 같다(`t118b.py eq`).
- **테스트 씬:** `T118b_Mag.tscn`·`T118b_Wind.tscn`·`T118b_Storm.tscn` + OBJ 줄(켜진 창 안 통과 = 꺾임/밀림/STORM, 창 밖 = 그대로, 능력 무효, 피날레 없음). OBJ 키 `depf`.
- **변경할 파일:** `BodyClass.gd`(`DEPLOY_F`) · `Turret.gd` + `Turret_Deploy.tscn` · `WindBelt.gd`·`GeoStorm.gd`·`PlasmaStorm.gd` · SVG · `tools/stage_sim/sim31.py`·`t118b.py` · 테스트 씬 3 + OBJ 줄 · `ReplayRunner.gd` · `AssetPreview`.
- **검증:** checks PASS · `t118b.py eq` fails 0 · `t118b.py obj` = ReplayRunner OBJ · 리플레이 1~75 + objects true · 스크린샷(예고 원 + 아이콘, 날아가는 탄, 켜진 기믹 + 줄어드는 테두리).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T118b-deploy-incoming.png`(T118b_Wind 준비 프레임 55: 노랑 "!" 탄이 날아감 + 생길 띠 점선 사각형 + 아이콘 원 안 위쪽 화살촉), `T118b-mag-on.png`(T118b_Mag 출발 0 프레임 약 110: 켜진 자기장 영역 + 바깥 노랑 남은 시간 테두리 + 꺾이는 우주선), `T118b-storm-on.png`(T118b_Storm 프레임 200: 켜진 폭풍 + 반쯤 줄어든 테두리).
- **남은 시간 테두리 자리:** 아이콘 원 둘레(반경 24) vs 기믹 바깥(반경 + 14) → **둥근 기믹은 바깥, 띠는 아이콘 원.** 첫 화면에서 폭풍(r 40) 그림이 아이콘 원과 테두리를 통째로 덮어 남은 시간이 안 보였다. 자기장 영역도 바깥 테두리가 "이 원 전체가 4초짜리"로 읽힌다(중력건 행성 고리와 같은 말투). 띠는 반투명이라 아이콘 원 테두리가 보인다.
- **탄이 우주선에 맞는가:** 무해(중력건과 같음) vs 맞으면 그 자리 설치 → 무해. 스펙은 "착탄 점에 닿으면 설치"만 정하고, 판정은 설치된 기믹 하나로 두면 "자리·때를 보고 피하거나 탄다"(스펙 깨달을 것)가 한 가지로 읽힌다. 탄까지 판정하면 봉인탄과 헷갈린다.
- **설치 기믹을 어떻게 붙이나:** 포대 자식 `Payload`(기존 노드 그대로) vs 포대가 export로 종류·크기를 받아 런타임 생성 → 자식. 에디터에서 크기·방향·회전을 기존 기믹 그대로 고치고 보이며, 판정 코드를 새로 쓰지 않아 기존 OBJ(T42·T65·T74·T58)와 같은 식이 보장된다.
- **자기장 영역 = 무엇:** 자기장 행성 영역(행성이 필요 — 중력이 생김) vs 지자기 폭풍 + 방향 고정 → 지자기 + `steady_spin`. "중력 없는 것만"(스펙)을 지키고 회전 수치(`MAG_TURN`)는 자기장 행성과 같다.
- 에셋 A/B: ASSETS "사람 선택 대기(나중에)" [T118b] 줄.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `Turret.gd` kind `DEPLOY`(`is_deployer`·`deploy_on`·`deploy_left`·`_place_payload`(`_enter_tree`·aim/reach setter), 그림 `_draw_deploy_badge`·`_draw_dep_icon`·`_draw_deploy_shot`·`_dashed_circle`) + `Turret_Deploy.tscn`, `WindBelt`·`GeoStorm`(`steady_spin`)·`PlasmaStorm` 설치 게이트, `BodyClass.DEPLOY_F`, `sim31.py`·`t118b.py`, 테스트 씬 3 + OBJ 11줄, `turret_deploy.svg` + 후보 `_candidates/turret_deploy_dome.svg`, `AssetPreview`, GIMMICKS PNG. StageBase 변경 없음.
- **튜닝 값:** 탄 = 봉인탄(예고 30·260 px/s), `DEPLOY_F` 240, period ≥ 240(테스트 480). 아이콘 원 20px, 남은 시간 테두리 4px(둥근 기믹 = 반경 + 14), 끝 30f 깜빡.
- **엔진 = 시뮬(헤드리스 OBJ):** dep_mag_on WIN 141 · dep_mag_late MAP_OUT 590 · dep_mag_ends_inside MAP_OUT 515(안에서 꺼져 덜 꺾임) · dep_mag_ability_off MAP_OUT 290 · dep_wind_on WIN 201 · dep_wind_late MAP_OUT 590 · dep_wind_ability_off MAP_OUT 290 · dep_storm_on STORM 96 · dep_storm_late WIN 515 · dep_storm_ability_off WIN 215 · dep_storm_shield WIN 215. 첫 시도 8/11 — 폭풍 씬 WIN 3줄이 1프레임 빨랐음(Goal 1050 = 프레임 213 거리가 정확히 44, 동률) → Goal (1053,400)로 옮겨 11/11.
- **sim31 = sim30:** `t118b.py eq 0 20` 99배치 28,092입력 · `eq 1 30` 109배치 32,212입력 fails 0(T110a·T110b·T118a 표 포함). 첫 판은 평소 바람·지자기까지 피날레에서 끄는 실수로 s55fin 1건 DIFF → 설치 줄만(값 2) 피날레 게이트로 고침.
- **리플레이 1~75 + objects:** 헤드리스 전체 DONE 모두 true(all_win·deterministic·idle_fails·all_star·base_no_star·items·objects_ok, OBJ 146줄). 남은 시간 테두리 자리 변경(그림만)은 전체 리플레이 시작 뒤에 했음.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 피날레 진입 프레임 게이트는 OBJ로 안 잼(바람·자기장 = 판정 순간, 폭풍 = 프레임 시작 — 76~80 피날레에 설치 기믹을 두지 않으면 무관). 바람 띠 테스트는 rotation −90°만. 착탄 점 아이콘은 코드 그림(SVG 아님). 한 포대 = 기믹 하나.
