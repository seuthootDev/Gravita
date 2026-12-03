# Stage 2 — 달의 춤

> 150줄 이내. 다음 스테이지 바퀴는 이 문서의 "구현 결과"만 읽는다. 그러니 거기에 핵심을 모은다.

## 설계 (구현 전에 작성)
- **새 메커니즘:** 공전하는 위성(달)의 약한 중력 + 안쪽 궤도를 도는 인공위성 장애물.
- **이전 메커니즘 조합:** 행성 중력 + 진행 방향 추진(Stage1).
- **플레이어가 깨달아야 할 것:** "달이 지나가는 순간 그 뒤를 스치면, 달이 나를 끌어당겨 Goal 쪽으로 꺾어 준다."
- **레이아웃 스케치:** 월드 = 화면 한 장(1152×648). 카메라 고정, Goal이 첫 화면에 보인다(화살표 불필요).
```
 S→ (80,140) 느린 표류
            . . 달 궤도 r=180 (시계 방향, 왼쪽에서 출발해 위로) . .
        M(420,360)       P (600,360) Gas R=50         G (880,380)
            행성 중력권 r=230 · 인공위성 x 궤도 r=100 (반시계)
```
- **수치:** world_bounds (0,0,1152,648) · fuel_seconds 2.0 · Ship (80,140) 속도 (50,0)
  - Planet (Planet_Gas) (600,360): body_radius 50, gravity_strength 3.0e7, gravity_min_dist 60, gravity_radius_scale 0.8846(→230)
  - Moon (Obstacle_NaturalSatellite): orbit_radius 180, orbit_speed 0.5, phase_rad π, gravity_strength 6.0e6, gravity_radius 120, gravity_min_dist 40
  - Satellite (Obstacle_ArtificialSatellite): orbit_radius 100, orbit_speed -1.1, phase_rad 0
  - Goal (880,380): 행성 중력권(r=230) 바깥. Stage1과 같은 표준(원 26, `ui/goal.svg` 0.59)
  - `Planet/MoonOrbit`: GravityViz 재사용, r=180 흐린 점선(달 궤도 안내, 물리 없음)
- **별 위치·별 해법:** StarPickup (806,315) = 해법 리플레이의 125프레임 우주선 위치(엔진 궤적 덤프, T12). 해법은 그대로. 달 궤도를 벗어나 Goal로 들어가는 길목. 행성 중심 210, Goal 100, 무추진 경로 200.
  - Space를 끝까지 누르고 있어도 깨지지만(남은 17%, ★2) ★3은 달에 잡힌 뒤 손을 떼야 한다.
- **설계 근거 (Python 복제 시뮬):** 시작 22~36프레임, 길이 ~70프레임 이상이면 WIN. 짧으면 달에 부딪히거나
  인공위성·행성에 떨어진다. **같은 입력에서 달 중력을 끄면 전부 MAP_OUT**(1개 예외) → 달 스윙바이가 필수다.

## 해법
- **solution_thrust:** `[56, 208]` (화면 프레임 60Hz, 시뮬 0.5배 — T13b. 이전 `[28, 104]`)
- **말로 설명:** 0.5초 뒤부터 1.3초 Space. 행성 위쪽을 스치는 순간 위로 올라오는 달 뒤를 지나며 아래로 꺾여 Goal에 들어간다.
- **연료 사용:** 63% (허용 범위 40~85%) → 남은 37%로 ★3.
- **방치 시 결과:** FAIL(PLANET_COLLISION) — 약 9.7초 표류 뒤 행성에 떨어진다.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T5-stage2-start.png`(표류 중, 9초 무렵), `docs/screenshots/T5-stage2.png`(클리어 ★3)
- 검토한 대안 → 추천안 → 이유:
  - Goal (840,350) vs **(880,380)** → 후자. 첫 스크린샷에서 행성 중력권 점선이 Goal 비콘을 가로질러 지저분했다. 바깥으로 빼도 해법 창이 비슷하다.
  - 달 궤도 표시 없음 vs **흐린 점선 r=180** → 후자. 달은 움직이므로 "언제 어디로 올지"가 보여야 타이밍 퍼즐로 읽힌다. 중력권(밝은 점선)보다 흐리게 해 구분된다.
  - 넓은 월드 + 화살표 vs **화면 한 장** → 후자. 행성·달·Goal 관계가 한눈에 보여야 한다. 화살표는 BACKLOG 유지(T6~).
  - 인공위성은 안쪽 궤도(r=100)에만 둔다. 추진이 짧아 행성 쪽으로 파고드는 경로를 벌하는 역할로 충분하다. 해법 경로와 겹치면 2번째 스테이지로는 과하다.

## 구현 결과 (마감 시 작성)
- **T15b 재설계(2026-12-03):** 행성 = **Medium**, 달 = **Large** 위성. 위치·해법 `[56,208]` 그대로(63%), 엔진 WIN frames=264 star=true.
- **최종 수치:** 설계 절 그대로(Goal·해법은 리뷰 반영 후 값). 씬 `scenes/stages/stage2/Stage2.tscn`.
- **ReplayRunner 출력:** `[REPLAY] stage2 WIN frames=131 fuel_left=0.37` ×2 · `IDLE FAIL(PLANET_COLLISION) frames=583`
- **별 (T12):** 해법 리플레이 `star=true`, 프레임·연료 수치는 위와 같다. 첫 화면 [스크린샷](../screenshots/T12-stage2-star.png). 리뷰: 별이 행성 중력권 점선(반경 ~230) 위에 걸친다. 경로가 그 선을 가로지르는 구간이라 달 궤도(180)·Goal(100 거리) 사이에서 피할 곳이 없다 → 그대로 둠(별 헤일로가 선을 가려 읽힘).
- **회귀:** stage1 `WIN frames=149 fuel_left=0.52` ×2, `DONE all_win=true deterministic=true idle_fails=true`. FlowRunner `[FLOW] DONE ok=true`(이제 Stage1 클리어 → "다음 스테이지" → Stage2 확인).
- **탐색 도구:** `tools/stage_sim/` (`sim.py` 복제 시뮬, `scan.py` Stage2 기본값, `fine.py` 창 지도). `cd tools/stage_sim && python fine.py '{}'`.
- **스크린샷:** [클리어](../screenshots/T5-stage2.png), [표류](../screenshots/T5-stage2-start.png)
- **다음 스테이지가 알아야 할 것:**
  - Python 복제 시뮬이 엔진과 **프레임 단위로 일치**했다(WIN 131 = 131). 이동체는 `sim_time = frame*DT`(스텝 전 값)로 위치를 계산하고, 초기 `rotation=0`이라 첫 프레임 추진은 +X다.
  - 탐색 요령: (시작, 길이) 격자를 돌려 WIN 영역 지도를 찍고, 같은 입력을 "새 메커니즘 끄고" 다시 돌려 WIN이 사라지는지 본다 → 메커니즘이 필수인지 증명된다.
  - Goal 위치는 격자 탐색 후보 중 중력권 점선과 안 겹치는 곳을 고른다(첫 스크린샷에서 겹침이 보였다).
  - 위성 프리팹 충돌 반경: 달 14, 인공위성 12(우주선 18을 더해 판정). 위성 `gravity_min_dist`는 충돌 거리(32)보다 크게(40) 둬야 달에 빨려 드는 경로가 줄어든다.
  - 궤도 안내선은 `GravityViz.gd`를 다른 이름(`MoonOrbit`)으로 붙이면 된다(이름이 `GravityViz`면 행성이 반경을 덮어쓴다).
  - ReplayRunner에 `only_stage` export가 생겼다. 클리어 스크린샷용 임시 씬: `hold_frames=900, only_stage="stageN"`.
  - Stage2가 `STAGES` 마지막이라 클리어 패널 첫 버튼은 "스테이지 선택"이다. T6에서 stage3를 넣으면 "다음 스테이지"가 된다.
- **T13b 0.5배 속도(2026-12-03):** 해법 `[56, 208]` → `[REPLAY] stage2 WIN frames=261 fuel_left=0.37 star=true` ×2 · `IDLE FAIL frames=1165`. 아래 "설계 근거"의 프레임 수치는 1배 속도 기준(×2 하면 근사).
- **T13c 물리 값 직접 조정(2026-12-03):** 해법 `[56, 208]` 그대로(값 환산 뒤 프레임 궤적 동일, 중력만 ×0.9). 창(엔진 격자): 길이 152에서 시작 48~92(44프레임). 달 끄면 99개 입력 모두 실패. `[REPLAY] stage2 WIN frames=264 fuel_left=0.37 star=true` ×2 · `IDLE FAIL frames=1169`.
