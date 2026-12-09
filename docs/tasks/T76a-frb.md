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
- 스크린샷: `docs/screenshots/T76a-frb.png`(대표: 파면이 막 우주선을 지나 속도 200 → 241), `T76a-frb-warn.png`(비행 중 예고 호 ¾ 차오름). 준비 단계에서 파면이 퍼지는 화면(링 + 잔물결 2겹)도 봄. 비행 화면은 임시 정지 씬(`_tmp`, 바퀴 끝에 지움)으로 찍었다.
- 파면 밝기: 영향권으로 갈수록 거의 사라짐 / **바깥에서도 선 알파 ≥ 0.55** → 추천: 뒤. 밀림은 영향권 끝 근처에서도 일어나는데, 첫 그림은 거기서 파면이 흐려 "무엇이 밀었는지" 안 읽혔다.
- 예고: 몸체 둘레 맥동(밝기만) / **위에서 시계로 차오르는 호(시계 바늘처럼 남은 시간)** → 추천: 뒤. 언제 터지는지 양으로 읽혀 출발 때를 맞출 수 있다. 차오름은 자기장 호(spin 방향으로 계속 돎)와 달리 한 번 차고 터진다.
- 색: 바람 크림 · 자기장 노랑 · 중력 파랑 점선 · 블랙홀 보라 · 목표 초록과 겹치지 않는 **아쿠아마린 `#66FFD9`**. 목표 비콘(연초록)과 가장 가깝지만 모양(꽉 찬 비콘 vs 퍼지는 링)으로 구별된다.
- 몸체 SVG: 짙은 남보라 + 방출점·물결 원 → 테두리·헤일로 없음, 행성 6종·자기장(남색 금속 + 노란 자기력선)과 구별된다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `AbilityPlanet` FRB(`is_frb`·`frb_front`·`frb_push`·`_draw_frb`, `in_zone` false), `Planet_Frb.tscn` + `frb_planet.svg`, `StageBase._frb_accel`(바람 줄) + `_frb_prev` + `frb_pushes`, `BodyClass` FRB 표, `sim18.py`·`t76a.py`, `T76a_Frb.tscn` + OBJ 6줄(`pushes` 키, ReplayRunner `_run`이 `frb_pushes`를 읽음), `AssetPreview`에 FRB.
- **튜닝 값·수치:** 주기 180프레임(3초), 파면 4 px/프레임(240 px/s), 밀기 120 px/s, 예고 60프레임. Medium: 파면 수명 = (240 − 50)/4 ≈ 48프레임. 테스트 배치(Medium (576,324), 우주선 (110,100)·(200,0)): 출발 0~105는 한 번 밀려 위·오른쪽으로(출발 60 = (646,136)에서 밀려 Goal (1005,197)), 출발 120~165는 파면이 비켜 감(n 0) → 출발 창이 넓다. 밀기 120은 속력 200 언저리 비행을 20~30° 꺾는다.
- **엔진 = 시뮬(헤드리스 OBJ, 첫 시도 일치):** frb_push WIN 307 (1회) · frb_miss(출발 120) MAP_OUT 488 (0) · 능력 무효 MAP_OUT 428 (0) · 중력 제거(출발 90) MAP_OUT 354 (1) · 상한 210 WIN 327 (1) · 한 번만(우주선 (646,324)·(300,0), 출발 4) 행성 충돌 173 (1; 기억 끄면 시뮬에서 2회 밀려 MAP_OUT 162). `objects_ok=true` 2회. sim18은 t74 배치에서 sim17과 같은 결과.
- **리플레이 1~42:** 헤드리스 5병렬 21초, DONE 42줄 전부 true(42는 아직 원형 바람판).
- **스크린샷:** `docs/screenshots/T76a-frb.png`, `docs/screenshots/T76a-frb-warn.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~42 + OBJ) · 회귀 ✓(ReplayRunner. FlowRunner는 흐름·HUD 변경이 없어 돌리지 않음)
- **알려진 한계·BACKLOG:** 밀릴 때 우주선 효과 없음. FRB 행성에 `bob`(흔들림)을 주면 시뮬과 어긋난다. 에디터 로그에 `loop_sync`의 "Failed loading frb_planet.svg" 1줄 — SVG를 디스크에 먼저 쓰고 import 전에 다시 불러 생긴 일시 오류(import 뒤 게임에서 정상 표시, C11 통과).
