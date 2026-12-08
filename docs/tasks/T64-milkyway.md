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
- 스크린샷: `docs/screenshots/T64-milkyway.png`(대표: 길 위 상한 속력 397, 소행성보다 먼저 오른쪽 굽이), `T64-milkyway-prep.png`(준비 단계: 입구·띠·출구 화살촉·흐르는 별 점), 클리어 패널(출구 접선 = 왼쪽으로 내려 Goal, 저장 안 함).
- 띠 모양: 굵은 단색 선 / 별 점만 / **옅은 빛 3겹(30·18·9px) + 밝은 심선 2px + 흐르는 별 점** → 추천: 마지막. 단색 선은 반사판·자기력선처럼 "단단한 물체"로 읽히고, 별 점만이면 길 폭이 안 보인다. 옅은 겹은 은하수다운 빛 띠이면서 판정이 없다는 인상(닿아도 안 죽음)을 준다.
- 방향 표시: 흐르는 별 점(70px/초, 입구 → 출구) + **출구 화살촉·고리**. 정지 화면에서는 점 흐름이 안 보여 화살촉을 더했다. 입구는 도는 별빛 고리(`milkyway_gate.svg`)라 웜홀(파랑·주황 소용돌이)과 구별된다.
- 길 위 우주선: 선체가 접선을 따라 돌고 불꽃이 보여 "레일 위에서 밀고 있다"가 읽힌다. HUD 속도가 길 위 속력(상한 397/410)을 보여 준다. 길 안쪽 행성 영향권 링이 길과 겹쳐도 우주선이 휘지 않아 "길 위는 중력 없음"이 보인다(레일을 없애면 같은 출발이 행성에 휘어 맵 밖 — OBJ `rail_removed`).
- 탑승 순간 입구 점으로 옮기는 점프(최대 38px)는 입구 고리 안이라 눈에 띄지 않았다. 웜홀(Area, 한 프레임 늦음)과 달리 기하 판정이라 시뮬과 같은 프레임.
- 남은 판단(36에서 다시 봄): 길 위에서는 밀기만 되고 줄일 수 없다 → 36 "소행성 틈" 은 "언제 타나(출발 때) + 길 위에서 밀어 앞지르나"의 두 판단으로 만든다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `BodyClass`(`MILKY_GATE_RADIUS` 20·`MILKY_SUBDIV` 16), `MilkyWay.gd/.tscn`(+ 자식 `Gate` 스프라이트), `Ship_Player`(`riding`·`ride_s`·`ride_speed`, `board`, `ride_step`), `StageBase` 루프(탄 프레임 = 중력·접촉·능력 건너뜀), `milkyway_gate.svg`(AssetPreview), `sim15.py`·`t64.py`, `T64_Rail.tscn` + OBJ 6줄, ReplayRunner `remove`가 배열도 받음.
- **튜닝 값·수치:** 입구 판정 = 중심 거리 < 20 + Reach 18. 레일 한 번만 탄다(`used`). 길 위 추진 = 130px/s² 속력만, 상한 = 스테이지 `max_speed`. 테스트 길이 1226px: 속력 200이면 6.1초, 끝까지 밀면 4.2초.
- **엔진 = 시뮬(헤드리스 OBJ, 두 번 같음, 첫 시도 일치):** 그대로 타기 HAZARD 250 · 길 위 밀기 WIN 281 · 2초 늦게 출발 WIN 593 · 보호막 WIN 473(깨짐 248) · 레일·소행성 없앰 MAP_OUT 403 · 소행성 없앰 WIN 473. 기존 OBJ 40줄 그대로 `objects_ok=true`. sim15는 t58 배치에서 sim14와 같은 결과.
- **리플레이 1~34:** 스테이지별 헤드리스 34번(4병렬 18초), DONE 줄 전부 true.
- **스크린샷:** `docs/screenshots/T64-milkyway.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~34 + OBJ 46) · 회귀 ✓(ReplayRunner. FlowRunner는 흐름·HUD 변경이 없어 돌리지 않음)
- **알려진 한계·BACKLOG:** 길 위에서는 반사판·정거장·능력 영역(열 포함)이 멈춘다 — 길 위에 정거장을 두면 안 받는다. 웜홀 끝점을 길 위에 두지 않는다. 레일 노드는 돌리거나 키우지 않는다(점 = 위치 + 오프셋).
