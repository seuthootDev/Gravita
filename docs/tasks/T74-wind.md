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
- (작성 예정)

## 구현 결과 (마감 시 작성)
- (작성 예정)
