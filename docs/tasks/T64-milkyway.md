# T64. 은하수 길 (레일 이동) 🔍

> PLAN.md T64 + 아이디어 문서 `docs/superpowers/specs/2026-12-08-stage31-40-ideas.md` 4절(사람 8절)이 원본 요구사항이다. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 맵 위 빛의 띠(곡선 레일). 입구에 닿으면 탑승(속도 조건 없음) → 띠를 따라 실제로 이동(중력 없음, 추진 = 길 위 속력만, 상한 그대로) → 끝 접선 방향·같은 속력으로 내림. 길 위 장애물에 닿으면 실패. 시뮬 `sim15` = 엔진 프레임 일치(테스트 씬 리플레이), 스크린샷 자체 리뷰, 리플레이 1~34 그대로(35는 ⏸).
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — `MILKY_GATE_RADIUS` 20(입구 원, 탑승 = 우주선 중심 거리 < 20 + Reach 18), `MILKY_SUBDIV` 16(조절점 한 칸을 나누는 수).
  - `scenes/objects/space_objects/MilkyWay.gd` + `MilkyWay.tscn`(Node2D, 그룹 `ship_contact`·`sim_mover`) — export `points`(조절점, 노드 기준 오프셋, 첫 점 = 입구, 끝 점 = 출구). 조절점 → 균일 Catmull-Rom(끝 점은 복제) → 폴리라인 + 누적 길이. `sample(s) -> [pos, dir]`, `length`, `ship_contact`(입구 닿으면 `ship.board(self)`, 한 판 한 번). 띠·흐르는 별 점·출구 표시는 `_draw`(`sim_tick(t)`만), 입구 그림 = 새 SVG.
  - `scenes/objects/ship/Ship_Player.gd` — `riding`(레일 노드)·`ride_s`·`ride_speed`, `board(rail)`(입구로 옮기고 속력 = 지금 속력), `ride_step(dt, thrust, frame)`(연료 소모 + 속력 += thrust_accel·dt(상한 max_speed) → s += 속력·dt → 끝을 넘으면 끝 + 접선 × 남은 거리, 속도 = 접선 × 속력, 내림).
  - `scenes/stages/StageBase.gd` — 탑승 중이면: 중력 합산 안 함, `sim_step` 대신 `ride_step`, `ship_contact` 오브젝트(반사판·정거장·다른 레일) 안 부름, `_apply_abilities` 안 부름(서리·자기장·열·요정·구름 멈춤). 보호막·Area 위험물·코로나·맵 밖은 그대로.
  - `assets/svg/space/milkyway_gate.svg` — 입구(별빛 고리 + 안쪽 소용돌이 점, 연보라-흰) → 에셋 선택 대기. AssetPreview에 추가.
  - `tools/stage_sim/sim15.py`(= sim14 + `rail=[dict(pts=[(x,y)…])]`, 출력 `board_f`·`exit_f`) + `t64.py`(테스트 배치 결과·프레임).
  - `scenes/tests/objects/T64_Rail.tscn` + `ReplayRunner.OBJECT_TESTS`.
- **접근 방법:**
  - 웜홀처럼 Area 시그널(한 프레임 늦음)을 쓰지 않고 `ship_contact`로 기하 판정(T23 규약) → 시뮬과 같은 프레임에 탄다. 탄 프레임에 우주선을 입구 점으로 옮긴다(최대 38px 점프, 입구 원 안이라 눈에 안 띔).
  - 길 위 상태는 (s, 속력) 두 수뿐 → 출구 상태가 길 모양으로 정해진다(아이디어 4절 "구간 수렴 장치"). 추진은 빨라지기만 한다(브레이크 없음).
  - 같은 보간 식: 엔진·시뮬 모두 같은 조절점 → 같은 Catmull-Rom 식 → 같은 누적 길이(Path2D 안 씀). 접선 = 그 선분 방향(16분할이라 꺾임이 작다).
  - 길 위에서는 우주선이 레일에 "붙잡혀" 있으므로 능력 영역·정거장·반사판이 길을 흔들지 않게 끈다(읽히지 않는 상호작용 금지). 웜홀 끝점을 길 위에 두지 않는다(규약). 아이템: 중력 배율은 길 위에서 효과 없음, 연료 1.5배는 탱크만, 보호막은 길 위 장애물을 한 번 통과(Area라 그대로).
- **검증 방법:** checks PASS. `t64.py` 결과·프레임 = ReplayRunner OBJ 줄: 기본(타고 그대로 → 길 위 소행성 HAZARD), 길 위 추진(먼저 지나 → 출구 접선 방향 Goal WIN), 늦게 출발(소행성이 지난 뒤 → WIN), 보호막(소행성 통과 WIN), 레일 없앰(행성 중력에 휘어 실패), 길 옆 행성 중력 무시(레일 위 WIN = 위 결과). 기존 OBJ 그대로 `objects_ok=true`. 리플레이 1~34 DONE true. 스크린샷: 준비 단계(흐르는 별 점 방향), 길 위 추진.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (마감 때)

## 구현 결과 (마감 시 작성)
- (마감 때)
