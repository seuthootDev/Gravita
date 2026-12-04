# T23. 단원 2 오브젝트: 펄서·반사판·충전 정거장 🔍

> PLAN.md T23 + 설계 `docs/superpowers/specs/2026-12-04-units-2-3-design.md` "단원 2" 표가 원본 요구사항이다.

## 설계 (구현 전에 작성)
- **목표:** 세 오브젝트 프리팹 + 수치 표(BodyClass) + 파이썬 시뮬(`sim11`). 테스트 씬 3개를 리플레이로 증명(결정성·엔진=시뮬 프레임·메커니즘을 끄면 결과가 바뀜). 스테이지 1~10 리플레이 그대로.
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — `PULSAR` 한 줄(등급처럼 고정), `REFLECTOR_*`, `CHARGER_*` 상수.
  - `scenes/objects/space_objects/Pulsar.gd/.tscn` — `gravity_source` + `sim_mover`. 켜짐·꺼짐은 **프레임 정수**로 판단: `(frame + phase) % (on+off) < on`(export는 초, `round(×60)`). 꺼지면 가속 0. 코어 KillZone(`PULSAR_COLLISION`)은 늘 켜짐.
  - `Reflector.gd/.tscn` — 선분(`length`, 노드 회전). StageBase가 부르는 `ship_contact(ship, frame)`에서 판정.
  - `ChargeStation.gd/.tscn` — 같은 `ship_contact`. 우주선 중심과 거리 < 정거장 20 + Reach 18이면 연료 += 지급량×30%(상한 지급량), 한 판 한 번, 빈 그림으로 바꿈.
  - `scenes/stages/StageBase.gd` — 출발 뒤 `ship.sim_step` 바로 다음에 그룹 `ship_contact` 노드의 `ship_contact(ship, frame)` 호출(맵 밖 검사 전).
  - `GameState.FAIL_TEXT` + ARCHITECTURE 표 — `PULSAR_COLLISION` "펄서에 충돌했습니다".
  - `tools/stage_sim/sim11.py` — sim10 + 펄서·반사판·충전 정거장. `tools/stage_sim/t23.py` — 테스트 씬 3개 배치를 시뮬로 돌려 프레임 출력.
  - `scenes/tests/objects/T23_*.tscn` 3개 + `ReplayRunner.OBJECT_TESTS`(기대 결과, 노드 제거 변형) → DONE 줄 `objects_ok=`.
  - SVG 4개: `space/pulsar.svg`, `space/reflector.svg`, `space/charger.svg`, `space/charger_empty.svg` → 에셋 선택 대기.
- **접근 방법:**
  - 반사·충전을 Area2D 시그널로 하면 물리 서버 한 프레임 지연(웜홀 `lag`)이 생긴다. 시뮬과 정확히 맞추려고 **StageBase 루프 안에서 기하로 직접** 판정한다(우주선 위치를 바꾸는 오브젝트라 지연이 궤적을 바꾼다).
  - 반사 판정(T15c 선체 캡슐): 선체 축 선분(중심 = 위치 + 앞 1.5, 반길이 9)과 판 선분의 거리 < 선체 반지름 5 + 판 반두께 4. 거리 = 끝점 4개의 점-선분 거리 최솟값(한 프레임 이동 6.8px < 접촉 9px라 두 선분이 교차하지 않는다). 법선 n = 판 쪽 가장 가까운 점 → 선체 쪽 점. `v·n < 0`일 때만 `v = (v − 2(v·n)n) × 0.9`, 위치를 n 방향으로 겹친 만큼 밀어내고 회전 = 속도 방향. 판 끝은 둥근 모서리처럼 동작한다.
  - 펄서 세기: Medium(6.75M)과 Large(13.5M) 사이 9.0M, 영향권 260, 최소 거리 60, 코어 반경 18. 링 색은 세기 순서(파랑~남색 사이). 켜짐 = 링이 맥동(밝기·굵기), 꺼짐 = 흐린 점선(α 0.28).
  - 모든 연출은 `sim_tick(t)`으로만(반사 섬광 = 맞은 프레임 이후 12프레임 감쇠).
- **검증 방법:** checks.sh PASS. 시뮬 `t23.py`의 결과·프레임 = 엔진 ReplayRunner `OBJ` 줄과 같다. ReplayRunner `objects_ok=true`, 1~10 `all_win=true`. 스크린샷: 펄서 켜짐·꺼짐, 반사 순간, 충전 전후.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T23-pulsar-on.png`, `T23-pulsar-off.png`, `T23-reflector.png`, `T23-charger-before.png`, `T23-charger-after.png` (+ AssetPreview에서 새 SVG 4개 확인).
- 펄서 꺼짐 표시: 링을 숨김 / 흐린 점선 / 회색 실선 → **흐린 점선(α 0.28) + 코어 α 0.55** → 영향권 크기는 계속 보여야 "곧 켜진다"를 계획할 수 있고, 켜진 링(실선·맥동)과 모양 자체가 달라 색맹에도 구별된다.
- 펄서 켜진 링: draw_arc 0~TAU는 시작·끝 반투명 캡이 겹쳐 오른쪽에 이음매가 보였다 → 닫힌 polyline으로 바꿈(재촬영에서 사라짐 확인).
- 반사 섬광: 처음엔 판 그림 밑에 그려져 안 보였다 → 그림을 `show_behind_parent`로, 섬광을 더 밝게(판 덧칠 + 맞은 점 원 3겹 + 흰 점). 12프레임(0.2초) 감쇠.
- 반사판 그림: 가로만 늘리는 1장 SVG(끝 볼트가 길이에 따라 조금 늘어남) vs 몸통·끝 3조각 → **1장** → 길이 120~200에서 끝이 어색하지 않았다. 더 긴 판이 필요하면 그때 3조각으로.
- 충전 정거장 색: Goal 초록과 헷갈리지 않게 연료(추진 불꽃) 주황 `#FFB547` + 번개. 쓴 뒤 회색 빈 칸. 연료 바가 91%→51%(1.02초)로 늘어난 것이 HUD에서 바로 보인다.
- 반사 판정: Area2D 대신 StageBase 루프 안 기하 판정 → 엔진·시뮬 프레임이 정확히 같다(아래 표). 웜홀처럼 `lag` 변형을 따로 볼 필요가 없다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 프리팹 `Pulsar`·`Reflector`·`ChargeStation`(`scenes/objects/space_objects/`), `BodyClass` 표 3묶음, `StageBase` `ship_contact` 그룹 호출, 실패 코드 `PULSAR_COLLISION`, 시뮬 `tools/stage_sim/sim11.py` + `t23.py`, 테스트 씬 `scenes/tests/objects/T23_{Pulsar,Reflector,Charger}.tscn`, `ReplayRunner.OBJECT_TESTS`(DONE `objects_ok=`), SVG 4개(AssetPreview에 추가).
- **튜닝 값·수치:** 펄서 body 18·영향권 260·세기 9.0M·min 60(최대 가속 2500, Medium 1875 < 펄서 < Large 3750). 반사 ×0.9, 접촉 = 선체 5 + 판 4. 충전 = 지급량 30%, 판정 20 + Reach 18.
- **엔진 = 시뮬 (ReplayRunner OBJ, 두 번 같음):** 펄서 꺼진 틈 출발 L120 WIN 445 / 켜진 때 L0 MAP_OUT 336 / 펄서 제거 L0 WIN 325 · 반사 WIN 270 / 판 제거 MAP_OUT 375 · 충전 WIN 208(79프레임에 충전) / 제거 MAP_OUT 282. MAP_OUT은 엔진이 `frame++` 전에 판정해 시뮬 fr − 1.
- **스크린샷:** `docs/screenshots/T23-reflector.png`(대표), 나머지는 위 목록.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~10 그대로 + objects_ok) · 회귀 ✓(ReplayRunner. FlowRunner는 흐름 변경이 없어 돌리지 않음)
- **알려진 한계·BACKLOG로 보낸 것:** 정거장·반사판이 우주선보다 나중 노드라 위에 그려진다(행성도 같음, 기존 규약). 판 끝은 둥근 모서리처럼 튕긴다(의도). 반사판 섬광이 우주선 위에 0.2초 겹친다.
