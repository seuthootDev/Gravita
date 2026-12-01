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
        M(420,360)       P (600,360) Gas R=50       G (840,350)
            행성 중력권 r=230 · 인공위성 x 궤도 r=100 (반시계)
```
- **수치:** world_bounds (0,0,1152,648) · fuel_seconds 2.0 · Ship (80,140) 속도 (50,0)
  - Planet (Planet_Gas) (600,360): body_radius 50, gravity_strength 3.0e7, gravity_min_dist 60, gravity_radius_scale 0.8846(→230)
  - Moon (Obstacle_NaturalSatellite): orbit_radius 180, orbit_speed 0.5, phase_rad π, gravity_strength 6.0e6, gravity_radius 120, gravity_min_dist 40
  - Satellite (Obstacle_ArtificialSatellite): orbit_radius 100, orbit_speed -1.1, phase_rad 0
  - Goal (840,350): Stage1과 같은 표준(원 26, `ui/goal.svg` 0.59)
- **별 기준:** ★3 ≥ 35% · ★2 ≥ 15% · ★1 클리어 → `star_thresholds = [0.15, 0.35]`
  - Space를 끝까지 누르고 있어도 깨지지만(남은 17%, ★2) ★3은 달에 잡힌 뒤 손을 떼야 한다.
- **설계 근거 (Python 복제 시뮬):** 시작 20~42프레임, 길이 66프레임 이상이면 WIN. 짧으면 달에 부딪히거나
  인공위성·행성에 떨어진다. **같은 입력에서 달 중력을 끄면 전부 MAP_OUT**(1개 예외) → 달 스윙바이가 필수다.

## 해법
- **solution_thrust:** `[24, 96]` (물리 프레임, 60Hz)
- **말로 설명:** 0.4초 뒤부터 1.2초 Space. 행성 위쪽을 스치는 순간 위로 올라오는 달 뒤를 지나며 아래로 꺾여 Goal에 들어간다.
- **연료 사용:** 60% (허용 범위 40~85%) → 남은 40%로 ★3.
- **방치 시 결과:** FAIL(PLANET_COLLISION) — 약 9.7초 표류 뒤 행성에 떨어진다.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: (작성 예정)
- 검토한 대안 → 추천안 → 이유: (작성 예정)

## 구현 결과 (마감 시 작성)
