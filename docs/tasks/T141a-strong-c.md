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
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)
