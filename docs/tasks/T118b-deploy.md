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
- **피날레:** 포대 `deploy_on`이 스테이지 `finale_active`를 직접 본다(바람·자기장 = 그 판정 순간 값). 폭풍 Area는 프레임 시작 `sim_tick` 값(시뮬은 프레임 시작 `infin`으로 같은 식).
- **그림(`_draw`, sim_tick만):** 늘 = 옅은 노랑 정해진 선 점선 + 착탄 점선 원(반경 = 기믹 크기, 띠는 짧은 변/2) + 원 안 설치될 기믹 아이콘(코드 그림: 자기장 = 회전 화살 호, 바람 = 화살촉 셋, 폭풍 = 분홍 소용돌이). 예고 = 포구 반짝임. 탄 = 노랑 탄 + 검은 ! 띠 + 꼬리. 켜진 동안 = 기믹 자체 그림 + 착탄 원 둘레 **줄어드는 노랑 테두리**(남은 시간 호). 꺼지기 직전 30f 깜빡.
- **SVG:** 몸체 `assets/svg/space/turret_deploy.svg`(노랑 포구 포대, 후보 2개 `_candidates/`에서 비교 → 추천안 적용, ASSETS 줄).
- **시뮬 sim31** = sim30 + turret kind `'deploy'`(`dep` = dict(kind 'mag'|'wind'|'storm', mag: `r`·`spin`, wind: `size`·`ang`·`acc`, storm: `r`)). 켜짐 마스크 ON[f](파이썬에서 미리) → 바람 = `WBon[j, f]`, 자기장 = 지자기 줄(고정 방향) + `GEOon[j, f]`, 폭풍 = 꺼진 프레임 자리를 멀리(1e9) + `STdep[j]`면 프레임 시작 `infin`에 없음. 바람·자기장도 `infin`이면 없음. 출력 `dep_f`(켜진 기믹 안에 있던 평소 프레임 — 엔진 `deploy_frames`). 새 것이 없으면 sim30과 비트까지 같다(`t118b.py eq`).
- **테스트 씬:** `T118b_Mag.tscn`·`T118b_Wind.tscn`·`T118b_Storm.tscn` + OBJ 줄(켜진 창 안 통과 = 꺾임/밀림/STORM, 창 밖 = 그대로, 능력 무효, 피날레 없음). OBJ 키 `depf`.
- **변경할 파일:** `BodyClass.gd`(`DEPLOY_F`) · `Turret.gd` + `Turret_Deploy.tscn` · `WindBelt.gd`·`GeoStorm.gd`·`PlasmaStorm.gd` · `StageBase.gd`(`deploy_frames`) · SVG · `tools/stage_sim/sim31.py`·`t118b.py` · 테스트 씬 3 + OBJ 줄 · `ReplayRunner.gd` · `AssetPreview`.
- **검증:** checks PASS · `t118b.py eq` fails 0 · `t118b.py obj` = ReplayRunner OBJ · 리플레이 1~75 + objects true · 스크린샷(예고 원 + 아이콘, 날아가는 탄, 켜진 기믹 + 줄어드는 테두리).

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
(작성 예정)

## 구현 결과 (마감 시 작성)
(작성 예정)
