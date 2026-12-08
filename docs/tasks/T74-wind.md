# T74. 바람대: 직선(STEVE)·원형(금성) 🔍

> PLAN.md T74 + 아이디어 문서 `docs/superpowers/specs/2026-12-09-stage41-50-ideas.md` 1절이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 영역 안에서 일정한 가속(연료 안 씀)을 더하는 바람 두 가지. 직선 띠 = 직사각형 + 고정 방향, 원형 = 금성 행성 둘레 고리 + 접선 방향(시계/반시계). 둘 다 능력 무효로 꺼지고 속도 상한은 그대로. 테스트 씬 리플레이(순풍·맞바람·상한·원형 순/역·능력 무효), 시뮬 = 엔진, 스크린샷 자체 리뷰, 리플레이 1~40 그대로.
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — 바람 표: `WIND_ACCEL` 120(px/s²), `WIND_MARGIN` 30(고리 안쪽 = 몸체 + 30), `WIND_OUTER` 0.7(고리 바깥 = 영향권 × 0.7).
  - `scenes/objects/space_objects/WindBelt.gd` + `.tscn`(Node2D, 그룹 `wind_belt`·`item_target`·`sim_mover`) — export `size`(띠 길이 x · 폭 y, 기본 320×120), `accel`(기본 = `WIND_ACCEL`). 바람 방향 = 노드의 로컬 +x(노드 `rotation`으로 돌린다). `in_zone(pos)` = 로컬 좌표가 사각형 안(능력 꺼짐이면 false), `wind_accel(pos)` = 방향 × accel. `ability_on`·`is_ability_object()`·`body_radius`(가스 구름 규약 → 능력 무효 대상).
  - `scenes/objects/planets/AbilityPlanet.gd` — `Ability.WIND`(4). 영역 = 몸체 + 30 ≤ d < 영향권 × 0.7. `wind_accel(pos)` = 접선(시계 = `rel.rotated(+90°)`) × `spin` × `WIND_ACCEL`. 프리팹 `Planet_Venus.tscn`(+ 새 SVG `assets/svg/planets/venus_wind.svg`). 중력 아이템은 중력만 바꾼다(바람은 배율 밖).
  - `scenes/stages/StageBase.gd` — 출발 뒤 길 위가 아닐 때 **중력 합산과 같은 자리**(sim_step 전, 우주선의 이번 프레임 시작 위치)에서 `wind_belt` 그룹 + 바람 능력 행성의 `wind_accel`을 더한다 → `Ship.sim_step`의 속도 상한이 그대로 걸린다. `_apply_abilities`의 능력 행성 분기에서 WIND는 자기장으로 빠지지 않게 건너뛴다. 테스트용 `wind_frames`(바람 받은 프레임 수).
  - `tools/stage_sim/sim17.py`(= sim16 + `wind=[dict(p, size, ang, acc, item)]`, `planets` 항목 `ab='wind'`(+ `spin`), `wind_on=False` = 끔, 출력 `wind_f`) + `t74.py`(테스트 배치 결과·프레임).
  - `scenes/tests/objects/T74_Belt.tscn`·`T74_Venus.tscn` + `ReplayRunner.OBJECT_TESTS`, `AssetPreview`에 `venus_wind.svg`.
- **접근 방법:**
  - 바람 = 중력처럼 "더해지는 가속". 그래서 엔진에서도 시뮬에서도 중력과 같은 줄(적분 전)에 넣는다. 능력 영역(서리·자기장)은 적분 뒤에 판정하지만 바람은 속력을 바꾸므로 상한과 함께 적분돼야 "바람이 상한을 넘기지 않음"이 자연스럽다.
  - 원형 바람은 행성 능력(아이디어 1절) → `AbilityPlanet` 한 갈래로 넣어 능력 무효·ItemMark·HUD 대상 규칙을 그대로 쓴다.
  - 그림(`_draw`, `sim_tick(t)`만): 직선 = 옅은 보라 띠 + 양쪽 긴 변 + 바람 방향으로 흐르는 초록 세로 줄(울타리) + 화살촉 점 줄(은하수 길 말투). 원형 = 고리 원판 + 안·밖 경계 + spin 방향으로 도는 연노랑 구름 줄무늬 호와 화살촉. 능력 꺼짐 = 직선은 회색 옅은 띠(줄·화살촉 없음), 원형은 그리지 않음(다른 능력 행성과 같음).
- **검증 방법:** checks PASS. `t74.py` 결과·프레임 = ReplayRunner OBJ 줄: 순풍 WIN / 맞바람(띠 180° 회전) = 밀려 되돌아가 맵 밖 / 상한(max_speed 낮춤) = 늦게 WIN / 능력 무효 = 바람 없이 다른 프레임 / 원형 순방향·역방향·능력 무효가 서로 다른 결과. 기존 OBJ 그대로 `objects_ok=true`, 리플레이 1~40 DONE true. 스크린샷: 띠·금성 준비 단계, 비행 중, 능력 무효.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T74-wind.png`(대표: 금성 시계 바람이 우주선을 고리 따라 실어 돌림, 속도 243), `T74-wind-belt.png`(띠 순풍 통과 뒤 150 → 308). 준비 단계(아이템 바·SHIP 패널과 안 겹침)·띠 능력 무효(회색 옅은 띠 + 라임 ItemMark 링)도 봄. 비행 화면은 임시 자동 출발 씬(`time_scale` 0.25, 바퀴 끝에 지움)으로 찍었다.
- 띠 울타리 줄: 띠 폭을 꽉 채운 진한 초록 줄 / **아래쪽만 옅게, 높이 다르게 + 화살촉을 주 신호로** → 추천: 뒤. 첫 그림은 창살(벽·감옥)로 읽혔다(T65 커튼과 같은 교훈). 화살촉 3줄(12×8, 연초록 흰색)이 흐르는 방향을 멀리서도 준다.
- 고리 면: 굵은 `draw_arc` 한 바퀴 / **반원 다각형 두 개** → 추천: 뒤. 굵은 호는 시작·끝이 겹쳐 오른쪽에 가로 이음선이 보였다.
- 고리 색: 자기장 노랑 `C_MAG`과 같은 계열 / **크림-살구 `C_WIND`(1, .86, .62) + 굵은 옅은 구름 호** → 추천: 뒤. 자기장(꽉 찬 원판 + 가는 호)과 달리 몸체 둘레가 비어 있는 고리라 모양으로도 구별된다.
- 금성 그림: 진한 갈색 줄 / **옅은 황토 Y자 띠** → 추천: 뒤(진한 줄은 금 간 표면처럼 보였다).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `WindBelt.gd/.tscn`, `AbilityPlanet` WIND(`is_wind`·`wind_accel`·`_draw_wind`), `Planet_Venus.tscn` + `venus_wind.svg`, `StageBase._wind_accel`(중력 합산 줄) + `_apply_abilities` WIND 건너뜀 + `wind_frames`, `BodyClass` 바람 표, `sim17.py`·`t74.py`, `T74_Belt.tscn`·`T74_Venus.tscn` + OBJ 9줄, `AssetPreview`에 금성.
- **튜닝 값·수치:** `WIND_ACCEL` 120, 고리 몸체 + 30 ~ 영향권 × 0.7(Medium 80~168). 띠 300×120 순풍: 150 → 308(통과 79프레임). 금성 Medium 시계: (110,210)·180으로 위를 지나면 한 바퀴 실려 돈 뒤 빠져나감(최고 410 = 상한).
- **엔진 = 시뮬(헤드리스 OBJ):** 띠 순풍 WIN 183 · 맞바람 MAP_OUT 385 · 상한 200 WIN 219 · 옆바람 60° MAP_OUT 383 · 능력 무효 WIN 267 · 금성 시계 WIN 320 · 반시계 PLANET 136 · 능력 무효 PLANET 138 · 중력 제거 WIN 218(바람만 받아 고리 위쪽을 곧게). 첫 시도에서 띠 3줄이 1프레임 어긋났다 — 원인은 정수 좌표 동률(띠 경계·맵 경계 808·Goal 반경에 딱 닿음) → 시작 x 111, Goal (821,331), 옆바람 60°로 고쳐 전부 일치. `objects_ok=true` 2회, sim17은 t65 배치에서 sim16과 같은 결과.
- **리플레이 1~40:** 헤드리스 5병렬 21초, DONE 40줄 전부 true.
- **스크린샷:** `docs/screenshots/T74-wind.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~40 + OBJ 61) · 회귀 ✓(ReplayRunner. FlowRunner는 흐름·HUD 변경이 없어 돌리지 않음)
- **알려진 한계·BACKLOG:** 바람은 HUD 안내가 없다(화살촉으로만). 우주선에 "바람 받는 중" 효과가 없다(속도 숫자만 바뀜) — 41 입문에서 안 읽히면 `Ship.show_ability`에 바람 줄무늬를 더한다. 능력 무효 ItemMark는 원형이라 띠(사각형) 위에서는 띠 가장자리를 넘는다(그림만).
