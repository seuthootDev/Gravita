# T76a. 전파 돌풍 행성(FRB) 🔍

> PLAN.md "원형 바람을 뺀 이유와 새 오브젝트 고르기" + T76a가 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 행성이 3초마다 터져 고리 파면을 내고, 파면이 우주선을 지나는 프레임에 바깥쪽(행성 → 우주선)으로 120 px/s를 한 번 더한다. 파면 하나는 한 번만 민다. 능력 무효 = 돌풍 꺼짐, 중력 아이템은 중력만. 테스트 씬 리플레이 + 시뮬 = 엔진, 스크린샷(예고·파면), 리플레이 1~41 + objects 그대로.
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — FRB 표: `FRB_PERIOD_F` 180(프레임), `FRB_STEP` 4.0(px/프레임 = 240 px/s), `FRB_PUSH` 120(px/s), `FRB_WARN_F` 60(예고 프레임).
  - `scenes/objects/planets/AbilityPlanet.gd` — `Ability.FRB`(5) + export `burst_phase`(초, 0 = 프레임 0에 터짐). 파면(프레임 f): `k = (f + round(phase·60)) % 180`, 반경 `R(f) = 몸체 + k·STEP`, 살아 있음 = `R < 영향권`. `frb_push(prev, pos, f)` = 같은 파면 번호 `(f + ph) // 180`이 아직 안 밀었고 `|prev| > R(f−1)`(k = 0이면 몸체 − STEP)·`|pos| ≤ R(f)`·살아 있음 → 바깥 단위 × PUSH를 돌려주고 번호를 기억. `in_zone`은 늘 false(영역 능력이 아니다), `zone_radius` = 영향권.
  - `scenes/objects/planets/Planet_Frb.tscn` + 새 SVG `assets/svg/planets/frb_planet.svg`(→ 에셋 선택 대기).
  - `scenes/stages/StageBase.gd` — 출발 뒤 길 위가 아닐 때 바람과 같은 줄에서 `_frb_accel()` = Σ push / DT(→ 적분으로 속도 += push, 상한 그대로). `prev` = 직전 프레임 시작 위치(`launch()`에서 우주선 위치로 초기화, 매 출발 뒤 프레임 갱신 — 길 위 프레임도). 테스트용 `frb_pushes`(민 횟수).
  - `tools/stage_sim/sim18.py`(= sim17 + `planets` 항목 `ab='frb'`(+ `phase` 초), `frb_once=False` = 기억 끔(테스트 대조용), 출력 `frb_n`·`frb_f`(첫 밀림 프레임)) + `t76a.py`(테스트 배치 결과·프레임).
  - `scenes/tests/objects/T76a_Frb.tscn` + `ReplayRunner.OBJECT_TESTS`(키 `pushes` = 기대 `frb_pushes`), `AssetPreview`에 `frb_planet.svg`.
- **접근 방법:**
  - "파면이 지남" = 직전 프레임엔 파면 밖, 이번 프레임엔 안. 이번 위치만 보면 우주선이 안쪽으로 빠르게 들어올 때 놓치므로 두 위치를 쓴다. 출발 프레임은 prev = 지금(멈춰 있던 자리)이라 준비 단계에 지난 파면은 밀지 않는다.
  - 밀림은 가속으로 바꿔 중력 합산 줄에 더한다 → 바람처럼 상한이 저절로 걸리고, 엔진·시뮬이 같은 식(float 오차만).
  - 파면이 우주선보다 빠르다(240 vs 120)라 보통은 한 번 지나면 끝. 우주선이 파면보다 빨리 바깥으로 가다 되돌아오면(반사판 등) 같은 파면을 다시 만난다 → 번호 기억으로 막는다(테스트 `frb_once`).
  - 그림(`_draw`, `sim_tick`만): 예고 = 터지기 60프레임 전부터 몸체 둘레 호가 0 → 한 바퀴로 차오름 + 밝아짐. 파면 = 반경 R의 링(밖으로 갈수록 옅어짐) + 뒤에 옅은 잔물결 링 2개. 색 = 아쿠아마린(바람 크림·자기장 노랑·중력 파랑 점선과 구별). 능력 꺼짐 = 안 그림.
- **검증 방법:** checks PASS. `t76a.py` 결과·프레임·`frb_n` = ReplayRunner OBJ 줄(밀림 WIN / 출발 늦춰 파면 비켜감 / 능력 무효 / 중력 제거 / 상한 / 두 번 안 밂). 기존 OBJ 그대로 `objects_ok=true`, 리플레이 1~41 DONE true. 스크린샷: 예고, 파면이 지나는 순간.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)
