# T15b. 천체 크기 등급(S/M/L) 고정 물리 + 블랙홀 강화 + Stage 1~7 재설계

> PLAN.md T15b가 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다.

## 설계 (구현 전에 작성)
- **목표:** 천체 물리(반경·중력·영향권·최소 거리·링 색)를 그림이 아니라 크기 등급 표 한 곳에서 정한다. 블랙홀은 Large 행성 최대 가속의 3배. Stage 1~7을 이 값으로 다시 풀리게 맞춘다.
- **등급 표 (`scenes/core/BodyClass.gd`, 유일한 출처):** 최대 가속 = strength / min_dist².

  | 종류 | body | 영향권 | strength | min_dist | 최대 가속 | 링 색 |
  |---|---|---|---|---|---|---|
  | 위성 S | 10 | 90 | 0.40e6 | 40 | 250 | 흰색 흐림 |
  | 위성 M | 14 | 110 | 0.70e6 | 40 | 437 | 흰색 |
  | 위성 L | 18 | 130 | 1.10e6 | 40 | 687 | 흰색 밝음 |
  | 행성 S | 40 | 200 | 2.70e6 | 60 | 750 | 하늘색 |
  | 행성 M | 50 | 240 | 6.75e6 | 60 | 1875 | 파란색 |
  | 행성 L | 62 | 280 | 13.5e6 | 60 | 3750 | 남색(밝게) |
  | 블랙홀 | 코어 24 | 300 | 18.0e6 | 40 | 11250 (L의 3배) | 보라(자홍 쪽) |
  - 행성 반경 차 40→50→62 (25%, 24%), 위성 L(687) < 행성 S(750).
  - 값 근거: 사람이 괜찮다고 한 범위(Stage1 3750 = L, Stage2 1875 = M, Stage5 600 ≈ S)에 맞춰 기존 스테이지 변경을 줄인다.
- **변경할 파일:**
  - `scenes/core/BodyClass.gd` — 새 파일. `enum Size {SMALL, MEDIUM, LARGE}`, 행성·위성·블랙홀 표, 링 색·두께.
  - `PlanetGravity.gd` — export `size_class`(기본 MEDIUM). 물리 export(`gravity_strength` 등)를 없애고 표 값을 쓴다. `@tool`이라 에디터에서도 크기가 맞는다. 자식 `GravityViz`에 반경·색을 넣는다.
  - `NaturalSatellite.gd` — export `size_class`. 표 값, 몸체(충돌·스프라이트 = body/56) 적용.
  - `BlackHole.gd` — 표의 블랙홀 값. export 없음.
  - 행성 프리팹 6종·위성·블랙홀 `.tscn` — 물리 속성 줄 삭제.
  - `Stage1~7.tscn` — 물리 덮어쓰기 삭제, `size_class` 지정, 위치·Goal·별·연료·해법 재조정.
  - `loop/checks.sh` — C10: 스테이지 씬이 물리 속성이나 링 `dash_color`(`MoonOrbit` 궤도선 제외)를 쓰면 실패.
  - `tools/stage_sim/simb.py` — 등급 표를 쓰는 다중 천체 numpy 시뮬(행성·위성·블랙홀).
- **접근 방법:** 먼저 엔진을 바꾸고 ReplayRunner로 어느 스테이지가 깨지는지 본다. 깨진 스테이지는 등급 선택 → 위치·Goal 조정 → 시뮬 탐색 → 엔진 확정 순서로 고친다. 핵심 아이디어(1 오른쪽 위 살짝 휨, 3 소행성 주기 차선, 4 블랙홀, 5 웜홀, 6 크게 돌기, 7 달 위상 대기)는 유지한다.
- **검증 방법:** checks.sh(C10 포함), ReplayRunner 1~7 all true, FlowRunner ok=true, AssetPreview 등급 비교 스크린샷, 스테이지별 첫 화면 스크린샷.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T15b-bodies.png`(등급 비교, `scenes/tests/BodyClassPreview.tscn`) + 스테이지 1~7 첫 화면(게임 실행으로 직접 확인).
- 링 색: 첫 시안은 Large 남색(0.45,0.4,1)과 블랙홀 보라(0.71,0.48,1)가 비슷했다 → Large를 더 파란 남색(0.4,0.42,1), 블랙홀을 자홍 쪽 보라(0.82,0.45,1)로 → 한눈에 구별된다. 두께도 S 2 · M 2.5 · L 3.
- Stage 1: Large(영향권 280)는 출발 패널을 덮었다 → **Medium**으로 바꿈(첫 스테이지는 중간 크기, Large는 Stage 6에서 처음).
- Stage 4·5: 블랙홀 영향권(300)이 출발 패널 뒤를 지난다. 패널은 준비 단계에만 있고 T15 전에도 같았다 → 그대로 두고 BACKLOG.
- Stage 7: 달 궤도(200)가 Small 행성 영향권(200)과 겹쳐 궤도선이 가려진다. 다른 반경은 출발 창이 좁아(점수 13→5) 버렸다 → 그대로, 플레이 테스트에서 확인 요청.
- 등급 배정(각 스테이지): 1 M · 2 M+달L · 3 S+M · 4 블랙홀 · 5 S+블랙홀 · 6 L · 7 S+달L. 그림은 예전 그대로.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `BodyClass.gd`(표·링 색), 행성/위성/블랙홀 스크립트가 표를 쓴다(물리 export 삭제, 위성 몸체 반경도 등급). 프리팹·스테이지 씬의 물리 덮어쓰기 삭제, `size_class` 지정. `loop/checks.sh` C10. `BodyClassPreview.tscn`. 탐색 도구 `tools/stage_sim/simb.py`(다중 천체+소행성+웜홀, 엔진과 1프레임 차), `evalb.py`, `goalmapb.py`, `meta7g15.py`(Stage 7 출발 창·길이 여유 점수).
- **튜닝 값:** 위 표. 스테이지별 새 수치는 각 `docs/stages/stageN.md` "구현 결과" 첫 줄(T15b).
- **해법(1~7):** 1 `[40,220]` 2 `[56,208]` 3 `[150,274]` 4 `[100,190]` 5 `[120,210]` 6 `[100,204]`(fuel 2.0) 7 L276 `[276,376]`. 연료 60·63·69·75·62·87·83%.
- **ReplayRunner:** `DONE all_win=true deterministic=true idle_fails=true all_star=true`.
- **FlowRunner:** (아래 DoD)
- **필수성(시뮬):** 1 중력 끔 MAP_OUT · 2 달 없음 MAP_OUT · 4 중력 끔 MAP_OUT · 5 웜홀 없음 MAP_OUT · 6 중력 끔 MAP_OUT · 7 달 끔 WIN 0.
- **알려진 한계:** Stage 4는 바로 밀어도 깨진다(기다림 교훈 약화). Stage 7 궤도선 겹침. 블랙홀 링이 패널 뒤를 지난다.
