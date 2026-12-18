# T141a. 강화판 C — 혜성 · 초대질량 블랙홀 · 암흑 성운 (111~115용) 🔍

> PLAN.md T141a + 스펙 `docs/superpowers/specs/2026-12-18-stage111-120-ideas.md` 1·7절이 원본 요구사항이다. T136a/b와 같은 방식. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 원본(소행성·블랙홀·가스 구름)과 같은 규칙에 위험·크기만 더한 강화판 셋. 원본 수치·프리팹·동작은 그대로. 능력 무효 아이템은 강화판을 **원본 수준까지만** 내린다(혜성 = 소행성, 초대질량 = 블랙홀, 암흑 성운 = 제자리 가스 구름 — 숨김은 그대로). 시뮬 `sim36` = sim35 + 강화판 C, 강화판 C가 없으면 sim35와 비트까지 같음(eq fails 0). 테스트 씬 3 + ReplayRunner OBJ 줄 = sim36. 새 SVG 셋 추천안 → ASSETS "사람 선택 대기(나중에)". GIMMICKS 1절로 옮기고 3절 그림 칸 + 나란히 스크린샷.
- **수치(BodyClass 강화판 C 표 한 곳):**
  - 혜성: 몸통·표류 = 소행성 그대로(`DriftObstacle`, 몸통 Area `HAZARD`). 꼬리 = 중심에서 **진행 반대 방향** 선분 `COMET_TAIL_LEN` 140, 우주선 **중심** 거리 < `COMET_TAIL_HALF` 10 → `COMET`. 방향 = 이 프레임 표류 속도(직선 = `-drift_velocity`, 궤도 = 접선 반대).
  - 초대질량 블랙홀: `SMBH` 줄 = 몸체(코어) 24 그대로, 영향권 300 × 1.3 = 390, 세기 2,700만, min_dist 40. 강착원반 고리 = 반경 `DISK_RADIUS`, 띠 ±`DISK_HALF_W` 6, 틈 2개(마주 봄) 각 `DISK_GAP_DEG` 60°, `DISK_PERIOD` 360f에 한 바퀴(위상 = export `disk_phase_deg`). 판정 = 우주선 중심, |거리 − R| ≤ 6 **또는** 이 프레임에 고리를 건넘(프레임 시작 위치와 부호가 바뀜, SGR 링과 같은 식) 이고 그 각이 틈 밖 → `DISK`.
  - **고리 반경 바꿈(시작안 코어 × 2.4 ≈ 58 → 180):** 2,700만에서 원궤도 속력 √(GM/r) = 410(기본 상한)이 되는 r ≈ 160. 58 고리는 틈을 지나도 상한 때문에 반드시 코어로 빨려 들어 틈이 판단이 되지 않는다. 180이면 틈으로 들어가 안쪽에서 휘어 다시 틈으로 나오는 길이 생긴다.
  - 암흑 성운: 숨김 반경 = `radius` × `NEBULA_SCALE` 1.6, 노드 자리 = 시작점 + `travel` × 삼각파(시작점 → 끝점 → 시작점, 속력 `NEBULA_SPEED` 12 px/s, export `drift_phase` 초). 숨김 규칙은 가스 구름 그대로(우주선 중심).
- **능력 무효(원본 수준):** 혜성 → 꼬리 없음(그림도 꼬리 숨김). 초대질량 → `BLACK_HOLE` 수치, 고리 없음(그림 끔), 몸체 그림 그대로. 암흑 성운 → 반경 `radius`, 시작점에 멈춤, **숨김은 그대로**(원본 구름 수준. 원본 구름은 무효면 숨기지 않지만 강화판 무효 = 원본 "켜진" 수준).
- **실패 사유 둘:** `COMET`·`DISK` — `GameState.FAIL_TEXT` 값 = 번역 키 `FAIL_COMET`·`FAIL_DISK`, `fail_text()`가 `tr()`(옛 한국어 값은 키가 없어 그대로). CSV 13언어. 보호막 막음(`SHIELD_BLOCKS`, SGR·JET과 같은 띠 위험).
- **노드:** `Comet.gd`(DriftObstacle 상속, 그룹 `comet`·`item_target`, `is_ability_object`, `tail_hits()`, 꼬리 그림 = 코드 반투명 원 겹) + `Obstacle_Comet.tscn`. `BlackHoleSm.gd`(BlackHole 상속, `ability_on` 세터가 세기·영향권·고리, 그룹 `smbh`·`sim_mover`, `disk_hits(prev, pos, frame)`, 고리 그림 = 코드) + `BlackHole_Sm.tscn`. `DarkNebula.gd`(GasCloud 상속, `hides`·`_fit`·`sim_tick` 덮어씀) + `DarkNebula.tscn`. 원본 스크립트는 바꾸지 않는다(강화판 A/B와 같은 이유).
- **판정 자리:** 꼬리·고리 = `StageBase._apply_hazards`(적분 뒤, 포대 다음). 숨김 = `_apply_abilities` 그대로(성운 자리는 프레임 시작 `sim_tick`).
- **시뮬 `sim36`:** sim35 복사 + `lay['comet']` = 소행성 dict(+ `item`) — 몸통은 소행성 줄(6), 꼬리 줄 결과 18 `COMET`. `lay['smbh']` = [dict(p, phase 도, item)] — BB 종류 5 줄(무효면 BH 수치) + 고리 줄 결과 19 `DISK`. `clouds` 항목 `strong=True` + `travel`·`phase` = 프레임마다 자리(CLP) + 반경 × 1.6(무효 = 원본 r·제자리·숨김 남김). 전역 `ability_on=False`는 예전처럼(구름 전부 끔, 혜성·초대질량 = 원본 수준). lag 폴백 막음.
- **C13:** 강화판 C는 영역 겹침 대상 없음(꼬리·고리는 위험물, 성운 = 구름 규칙). 바꾸지 않음.
- **변경할 파일:** `BodyClass.gd`, `GameState.gd`(FAIL_TEXT·fail_text), `StageBase.gd`(_apply_hazards·SHIELD_BLOCKS), 새 스크립트 3·프리팹 3, SVG 3(`space/comet.svg`·`space/blackhole_sm.svg`·`space/dark_nebula.svg`), `strings.csv`(+`.translation`), `tools/stage_sim/sim36.py`·`t141a.py [eq|obj]`, 테스트 씬 3(`T141a_Comet`·`T141a_Smbh`·`T141a_Nebula`) + `ReplayRunner.OBJECT_TESTS`, `AssetPreview`, 문서(ARCHITECTURE·GIMMICKS·ASSETS·RULES).
- **검증 방법:** checks PASS, `t141a.py eq` fails 0, `t141a.py obj` = ReplayRunner OBJ(결과·프레임), objects 전부 true, 리플레이 1~110 true(StageBase·GameState를 건드렸으므로). 스크린샷: 원본·강화판·무효를 나란히 둔 진열 씬.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷(임시 진열 씬 `_tmp/showcase_c0/c1.tscn` + `showcase_c.gd`, 커밋 안 함): `docs/screenshots/T141a-strong-c.png`(왼쪽 원본 → 가운데 강화판 → 오른쪽 무효, 위 소행성·혜성 · 아래 가스 구름·암흑 성운) · `T141a-strong-c-smbh.png`(블랙홀 → 초대질량 → 무효).
- 혜성 꼬리: 대안 A 가는 선 하나 → 판정 폭(반폭 10)이 안 보여 스침이 억울함 / **B 판정 띠 폭 그대로 옅은 원 겹 + 가늘어지는 밝은 심(적용)**. 첫 그림(원 18개)은 구슬처럼 끊겨 보여 40개로 늘려 매끈한 띠로. 몸통은 소행성 실루엣 그대로 얼음색이라 "같은 돌, 꼬리 달림"이 읽힘.
- 초대질량 고리: 판정과 같은 각으로 그린 두 호(띠 12 + 옅은 겉 6 + 밝은 심) — 틈 두 개가 멀리서도 보임. 영향권 링은 주황 점선(블랙홀 보라와 갈림), 무효면 보라 점선·고리 없음으로 바로 블랙홀처럼 보임. 대안(SVG 안에 고리) → 회전·틈 위치가 판정과 어긋날 수 있어 버림.
- **고리 반경 58 → 180(설계 줄 참고):** 시뮬 확인 — 상한 410에선 고리(180) 안에 든 길은 전부 코어로(BH/DISK), 상한 600에서 틈을 지나 나오는 창이 생김(테스트 `smbh_gap` L 48~57). 스테이지는 초대질량 칸의 속도 상한을 600 안팎으로 두거나, 고리 밖 스침 + 틈 안쪽 Goal·웜홀 형태로 쓴다.
- 암흑 성운: 거의 검은 보라 + 숨김 경계 빛 테 — 커진 숨김 범위가 테로 바로 보임. 무효(오른쪽)는 원본 크기 테로 줄고 멈춤. 아래 Goal·별이 비쳐 보임(구름 규칙 그대로).
- 결함 확인: 테두리·헤일로 없음, 글자 없음, 겹침 없음.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `BodyClass` 강화판 C 표, `Comet.gd`·`BlackHoleSm.gd`·`DarkNebula.gd` + 프리팹 3, SVG 3, `StageBase`(`SHIELD_BLOCKS` + `COMET`·`DISK`, `_apply_hazards`·`_update_shield`), `GameState`(`FAIL_TEXT` 키 + `fail_text` tr), CSV 2키 × 13언어(+ `.translation`, 글꼴 서브셋), `sim36.py`·`t141a.py`, 테스트 씬 3 + OBJ 9줄, `AssetPreview` 3, GIMMICKS PNG 3.
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** comet_tail COMET 130 · comet_late(L 180) WIN 422 · comet_ability_off WIN 242 · smbh_disk(L 0) DISK 82 · smbh_gap(L 48) WIN 181 · smbh_ability_off MAP_OUT 294 · nebula_hides WIN 217 숨김 80 · nebula_late WIN 309 숨김 67 · nebula_ability_off WIN 217 숨김 51(= 원본 `cloud_hides`).
- **sim36 = sim35:** `t141a.py eq 0 20` 88배치 36,516 run fails 0.
- **리플레이 1~110 + objects:** 헤드리스 전부 DONE, false 0개.
- **스크린샷:** [`T141a-strong-c.png`](../screenshots/T141a-strong-c.png) · [`T141a-strong-c-smbh.png`](../screenshots/T141a-strong-c-smbh.png)
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(테스트 씬) · 회귀 ✓
- **알려진 한계:** 실패 문구 화면은 실제로 띄워 보지 않음(창 실행은 Enter 출발이 필요 — `.translation` 13개 갱신은 확인). 혜성 꼬리 판정은 우주선 중심(선체 캡슐 아님, 레이저·제트와 같은 말투). 고리 건넘 판정은 각을 이 프레임 자리에서만 본다(SGR 링과 같음). 설치탄 `Payload`·피날레 길은 강화판 C를 따로 다루지 않음.
