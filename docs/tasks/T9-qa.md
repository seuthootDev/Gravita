# T9. 마감 QA 🔍

> PLAN.md의 T9 절이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 5개 스테이지 리플레이 WIN, 시작→엔딩 흐름 스크린샷 체크리스트, BACKLOG 분류·처리, 진행도 저장 확인, Stage3 소행성 재배치(경로를 실제로 가로지름)와 시인성 개선.
- **변경할 파일:**
  - `scenes/stages/stage3/Stage3.tscn`, `docs/stages/stage3.md` — 소행성 위치·속도, 필요하면 해법 재탐색
  - `scenes/objects/space_objects/Obstacle_Asteroid.tscn` — `danger` 림(반투명 원, 충돌 반경 11 유지)
  - `tools/stage_sim/astsearch3.py` — 경로 가로지르기 탐색(새 파일)
  - `scenes/tests/FlowRunner.gd` — 마지막 스테이지 클리어 → 엔딩 도착 검사 추가
  - `scenes/startScreen/*` — 장식 행성 위치(BACKLOG T3)
  - `project.godot` — `saveflow_lite` 비활성화·`SaveFlow` 오토로드 제거(BACKLOG T2)
  - `.gitignore` — `__pycache__/`(BACKLOG T8)
- **접근 방법:**
  - 소행성: 소행성 없는 WIN 격자(시작×길이)를 만든 뒤, 표류 소행성 후보를 랜덤 탐색한다. 조건은 ① 비행 중반(40프레임 이후)에 경로를 가로질러 WIN 칸의 상당 부분을 죽인다. ② 살아남는 시작 창이 연속 8프레임 이상이다. ③ 해법 궤적이 소행성을 60px 안으로 스친다(눈에 보이는 아슬아슬함). ④ 시작 화면에 소행성이 보인다.
  - 시인성: SVG에 `danger` 림을 넣지 않고 씬에 반투명 `danger` 원 Sprite를 겹친다? → 새 에셋 대신 `asteroid_a.svg`는 그대로 두고, 프리팹에 `hazard_ring.svg`(danger 2px 링 + 옅은 채움)를 추가한다. 새 에셋이므로 "에셋 선택 대기"에 올린다.
  - 화면 밖 Goal 화살표(T4 BACKLOG): 월드가 화면보다 큰 스테이지가 있는지 확인하고, 없으면 "다음 목표"로 미룬다.
- **검증 방법:** checks.sh 통과, 헤드리스 ReplayRunner `all_win=true deterministic=true idle_fails=true`, FlowRunner `ok=true`(엔딩 포함), 진행도 저장 후 재실행 시 해금 유지, 흐름 스크린샷을 직접 보고 판단.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷:
- 검토한 대안 → 추천안 → 이유:

## BACKLOG 분류
(마감 시 작성)

## 플레이 흐름 스크린샷 체크리스트
(마감 시 작성)

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:**
- **DoD:**
- **알려진 한계·다음 목표로 미룬 것:**
