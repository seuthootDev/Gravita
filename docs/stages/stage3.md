# Stage 3 — 연쇄 스윙바이 (Slingshot Chain)

> 150줄 이내. 다음 스테이지 바퀴는 이 문서의 "구현 결과"만 읽는다. 그러니 거기에 핵심을 모은다.

## 설계 (구현 전에 작성)
- **새 메커니즘:** 행성 2개를 연달아 스윙바이한다 + 길을 가로지르는 표류 소행성(닿으면 HAZARD).
- **이전 메커니즘 조합:** 행성 중력 + 진행 방향 추진(Stage1), 타이밍(Stage2의 움직이는 장애물).
- **플레이어가 깨달아야 할 것:** "첫 행성이 살짝 들어 올린 궤도를 타고 둘째 행성 뒤를 돌면 Goal로 휘어진다. 연료는 끝까지 쓰지 말고 아껴라."
- **레이아웃 스케치:** 월드 = 화면 한 장(1152×648). 카메라 고정, Goal이 첫 화면에 보인다(화살표 불필요).
```
                                              G (1000,110)
                            B Ice (800,280) R=48 · 중력권 210
          A Rocky (330,380) R=44 · 중력권 200
                                 x 소행성 (714,416) → (-24,34)/s 왼쪽 아래로 표류
 S→ (40,560) 느린 표류 (25,0)
```
- **수치:** world_bounds (0,0,1152,648) · fuel_seconds 1.5 · Ship (40,560) 속도 (25,0)
  - PlanetA (Planet_Rocky) (330,380): body_radius 44, gravity_strength 1.6e7, gravity_min_dist 60, gravity_radius_scale 0.7692(→200)
  - PlanetB (Planet_Ice) (800,280): body_radius 48, gravity_strength 2.0e7, gravity_min_dist 60, gravity_radius_scale 0.8077(→210)
  - Asteroid (Obstacle_Asteroid) (714,416): drift_velocity (-24,34), 충돌 11(+우주선 18)
  - Goal (1000,110): 행성B 중력권 바깥(중심 거리 262). Stage1·2와 같은 표준(원 26, `ui/goal.svg` 0.59)
- **별 위치·별 해법:** StarPickup (662,448) = 해법 리플레이의 120프레임 우주선 위치(엔진 궤적 덤프, T12). 해법은 그대로. 두 행성 사이 오르막. 행성A 340·B 220, 무추진 경로 340.
- **설계 근거 (Python 복제 시뮬 `tools/stage_sim/sim3.py`):** WIN 창 = 시작 16~48프레임 · 길이 68~90프레임.
  - 같은 입력에서 행성A를 끄면 MAP_OUT, 행성B를 끄면 MAP_OUT → 두 행성 모두 필수(연쇄).
  - 길이 60 이하는 행성A에 떨어지거나 맵 밖.

## 해법
- **solution_thrust:** `[66, 192]` (T13c. 이전 `[50, 190]`)
- **말로 설명:** 약 1.1초 기다렸다가(소행성이 길을 비켜 갈 동안) 2.1초 Space. 행성A 아래를 스치며 위로 들려 행성B 뒤를 돌고 Goal로 꺾인다.
- **연료 사용:** 70% (허용 범위 40~85%).
- **방치 시 결과:** FAIL(PLANET_COLLISION) — 약 8.8초 표류 뒤 행성A에 떨어진다.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T6-stage3-start.png`(표류 중, 소행성은 이미 화면 밖), `docs/screenshots/T6-stage3.png`(클리어 ★3)
- 검토한 대안 → 추천안 → 이유:
  - 우주선 초속 70~80 vs **25** → 후자. 70이면 추진 시작 창이 0~0.4초뿐이라 사람이 반응할 틈이 없다. 25면 창이 0.8초로 넓어진다.
  - 소행성: 긴 추진만 막기(탐색 결과 없음) vs **이른 출발 막기** → 후자. 시작 창을 0.27~0.8초로 밀어 반응 시간을 주고, 눈에 보이는 "기다렸다 출발" 타이밍이 생긴다.
  - 행성A를 반 바퀴 크게 도는 경로 vs **A 아래를 스치며 살짝 들리는 경로** → 후자. 큰 선회 경로는 연료 1.5초 안에서 WIN 창이 안 나왔다. A를 끄면 MAP_OUT이라 연쇄는 성립한다.
  - 스크린샷 판단: 두 중력권 점선이 겹치지 않고 Goal과도 떨어져 깨끗하다. 소행성(26px, 회색)은 어두운 배경에서 눈에 덜 띈다 → BACKLOG(T9).

## T9 변경 (마감 QA)
- 소행성 재배치: (714,416)→(-24,34) 대신 **(867,218) → (53,-22)/s**. 이제 Goal 진입로를 가로지른다(`tools/stage_sim/astsearch5.py`, 지도 `astgrid3.py`).
  - 바로 출발(0~12프레임) + 1.17초 추진, 또는 28프레임 출발에 연료를 끝까지 쓰면 Goal 직전에 소행성과 충돌한다(HAZARD). 해법 [28,98]은 그대로 WIN(최소 거리 45, 충돌 29).
- 시인성: 프리팹에 `danger` 점선 링(`hazard_ring.svg`) + 스프라이트 26→33px. 스크린샷 `docs/screenshots/T9-03-stage3-asteroid.png`.

## 구현 결과 (마감 시 작성)
- **T15b 재설계(2026-12-03, 옛 수치를 대체):** PlanetA = **Small**, PlanetB = **Medium**(크기 차이를 처음 보여 준다). 위치·소행성 그대로. 해법 `[150,274]`(69%, 시작 150에서 길이 118~130 WIN). 엔진 WIN frames=429 star=true. 시뮬: 390프레임 늦게 출발 → HAZARD, 1848(한 주기) → 같은 WIN(FlowRunner 검사 유지).
- **T15c 관대한 판정(2026-12-03):** 선체 반경 10이 되어 390프레임 늦은 출발은 이제 소행성을 비껴 WIN. 엔진 스캔(12프레임 간격)으로 위험 창 = 지연 324~372, 1248~1296(각 약 1초) → FlowRunner 위험 위상 348. 해법 그대로, WIN frames=428.
- **최종 수치:** 설계 절 그대로. 씬 `scenes/stages/stage3/Stage3.tscn`, `GameState.STAGES`에 stage3 추가.
- **ReplayRunner 출력:** `[REPLAY] stage3 WIN frames=160 fuel_left=0.22` ×2 · `IDLE FAIL(PLANET_COLLISION) frames=530`
- **별 (T12):** 해법 리플레이 `star=true`, 프레임·연료 수치는 위와 같다. 첫 화면 [스크린샷](../screenshots/T12-stage3-star.png). 리뷰: 별이 행성B 중력권 점선 위다. "B 중력권 진입점"으로 읽혀 오히려 길잡이가 된다 → 그대로 둠.
- **회귀:** stage1 `WIN 149 0.52`, stage2 `WIN 131 0.37`, `DONE all_win=true deterministic=true idle_fails=true`. FlowRunner `[FLOW] DONE ok=true`.
- **스크린샷:** [클리어](../screenshots/T6-stage3.png), [표류](../screenshots/T6-stage3-start.png)
- **다음 스테이지가 알아야 할 것:**
  - `tools/stage_sim/sim3.py` = 행성 N개 + 표류 소행성 일반화 시뮬(`off=(i,)`로 행성 끄기, `ast_on=False`). 엔진과 1프레임 차(시뮬 159 / 엔진 160, Goal 판정 시점) — 창 가운데를 고르면 문제없다.
  - `explore3.py`(Goal 후보 격자 + 행성 끄기 비교) → `grid3.py`(WIN 지도) → `plot3.py`(궤적 PNG, matplotlib) → `astsearch2.py`(소행성 배치 랜덤 탐색) 순서로 썼다. T7은 `layout()`에 블랙홀을 넣고 `run()`에 코어 충돌을 추가하면 된다.
  - 우주선 초속이 빠르면 추진 시작 창이 0프레임 근처로 몰린다 → 초속을 25 정도로 낮춰 반응 시간을 확보하라.
  - Asteroid 프리팹의 `orbit_target`은 `../Planet`이 기본값이다. 행성 이름이 다르면 `NodePath("")`로 덮었다(표류 모드에선 안 쓰임).
  - Stage3가 `STAGES` 마지막이라 클리어 패널 첫 버튼은 "스테이지 선택"이다. T7에서 stage4를 넣으면 "다음 스테이지"가 된다.
- **T13b 0.5배 속도(2026-12-03):** 해법 `[50, 190]` → `[REPLAY] stage3 WIN frames=313 fuel_left=0.22 star=true` ×2 · `IDLE FAIL frames=1059`. 아래 "설계 근거"의 프레임 수치는 1배 속도 기준(×2 하면 근사).
- **T13d 소행성 차선(2026-12-03, 현재 값):** 소행성 2개(`Asteroid`·`Asteroid2`)가 Goal 앞 위쪽 차선 y=175를 x -40→1192로 40px/s 표류, `drift_period` 30.8초(1848프레임), `drift_phase` 12.9·28.3(반 주기 간격). 출발 전에도 움직인다. 해법 `launch_frame` 0·`[66,192]` 그대로.
  - 출발 프레임 L 스캔(해법을 L만큼 밀기, 엔진): **HAZARD = L 360~438(6.0~7.3초)·1284~1362(21.4~22.7초)**, 나머지 WIN★. 해법 창 = 위험 구간 사이 약 14초씩, frame 0은 위험까지 354프레임 여유. 한 주기 뒤(1848) 출발 = 같은 결과(FlowRunner).
  - 옛 대각선 경로 (26.5,-11)는 화면 밖까지 늘리면 행성A와 겹쳐서 버렸다. 이 절이 위 설계 절·T9 절의 소행성 수치를 대체한다.
- **T13c 물리 값 직접 조정(2026-12-03):** 중력 ×0.225로 옛 해법 MAP_OUT → `[66, 192]`. 창(엔진 격자): 길이 126에서 시작 38~130+프레임(1.5초 이상), 시작 66에서 길이 124~128. 0~14 출발은 소행성 HAZARD 유지(T13d 전 값). PlanetA·B 각각 끄면 MAP_OUT. `[REPLAY] stage3 WIN frames=343 fuel_left=0.30 star=true` ×2 · `IDLE FAIL frames=1063`.
