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
  - 시인성: 승인된 `asteroid_a.svg`는 그대로 두고, 프리팹에 `hazard_ring.svg`(danger 점선 링 + 옅은 채움)를 뒤에 겹친다. 새 에셋이므로 "에셋 선택 대기"에 올린다.
  - 화면 밖 Goal 화살표(T4 BACKLOG): 월드가 화면보다 큰 스테이지가 있는지 확인하고, 없으면 "다음 목표"로 미룬다.
- **검증 방법:** checks.sh 통과, 헤드리스 ReplayRunner `all_win=true deterministic=true idle_fails=true`, FlowRunner `ok=true`(엔딩 포함), 진행도 저장 후 재실행 시 해금 유지, 흐름 스크린샷을 직접 보고 판단.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: [시작](../screenshots/T9-01-start.png) · [선택](../screenshots/T9-02-select.png) · [Stage3 비행 중](../screenshots/T9-03-stage3-asteroid.png) · [Stage3 클리어](../screenshots/T9-04-stage3-clear.png) · [엔딩](../screenshots/T9-05-ending.png)
- 검토한 대안 → 추천안 → 이유:
  - 소행성 역할: 길이(과추진)로만 갈리는 배치(허용폭 2프레임) / A~B 사이 중반 가로지르기(탐색 결과 창이 너무 좁음) vs **Goal 진입로를 가로지르기** → 후자. 해법 창이 넓게 남고(시작 20~48 × 길이 4~16프레임), "바로 출발 + 1.17초 추진"과 "0.47초에 출발해 연료 끝까지"는 소행성에 맞는다(0.53~0.7초 출발이면 끝까지 눌러도 산다). 첫 화면부터 Goal 옆에 보여서 의도가 읽힌다.
  - 시인성: 크기만 키우기 vs **크기 26→33px + `danger` 점선 링(반경 21px)** → 후자. 링 색이 Goal(초록 점선)과 대비돼 "위험"이 바로 읽힌다(스크린샷 3·4).
  - 시작 화면 행성: (0.82,0.30) 로고 끝에 붙음 → **(0.84,0.66)** 왼쪽 아래 우주선과 대각선 균형. 로고·버튼과 겹치지 않는다(스크린샷 1).
  - 해법 [28,98]은 바꾸지 않았다(새 배치에서도 WIN, 소행성과 최소 45px — 충돌 29px).

## BACKLOG 분류
| 항목 | 결정 |
|---|---|
| [T2] saveflow_lite 경고·SaveFlow 오토로드 | **고침** — 플러그인 비활성화, 오토로드 제거(코드에서 안 씀). 애드온 폴더는 남김 |
| [T3] 시작 화면 행성 위치 | **고침** — (0.84,0.66) |
| [T2] 에디터 로그 "Identifier not found: GameState" | **닫음** — 오토로드 등록 전 기록, 이번 실행 로그에 없음 |
| [T4] 화면 밖 Goal 화살표 | **닫음** — 5개 스테이지 모두 월드=화면 한 장, Goal이 항상 보인다. 큰 월드를 만들 때 다시 연다 |
| [T6] 소행성 시인성 | **고침** — danger 링 + 크기 |
| [T8] `__pycache__` 추적 | **고침** — `.gitignore`, 추적 해제 |

## 플레이 흐름 스크린샷 체크리스트
- [x] 시작 화면 — 로고·버튼·장식 겹침 없음 (T9-01)
- [x] 스테이지 선택 — 별, 잠금, 포커스, 키 안내 (T9-02)
- [x] 스테이지 플레이 — HUD 연료·안내, 중력권 점선, 위험물 링 (T9-03)
- [x] 클리어 패널 — 별·남은 연료·다음 스테이지 (T9-04)
- [x] 엔딩 — ALL CLEAR, 총 별, 메뉴로 (T9-05)
- [x] 실패 패널 — T2-fail.png(이번 바퀴 변경 없음)
- [x] Stage5 클리어 → "엔딩 보기" → Ending: FlowRunner로 기계 확인
- [x] 진행도 유지: FlowRunner를 두 번 실행하면 둘째 실행 첫 줄이 직전 기록을 읽는다(`stage5_stars=3`, 새 프로세스)

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** Stage3 소행성 재배치, `Obstacle_Asteroid` 프리팹(DangerRing + 스프라이트 0.34), `assets/svg/space/hazard_ring.svg`, FlowRunner(Stage5→엔딩, 진행도 유지 출력), StartScreen 행성 위치, `project.godot`(SaveFlow 제거), `.gitignore`, `tools/stage_sim/astsearch5.py`·`astgrid3.py`
- **튜닝 값·수치:** 소행성 (867,218) → (53,-22)/s, 충돌 반경 11 유지. 해법 [28,98] 그대로, 남은 연료 22%(★3)
- **ReplayRunner:** 5개 모두 WIN(stage1 149/0.52 · stage2 131/0.37 · stage3 160/0.22 · stage4 212/0.45 · stage5 199/0.44), `all_win=true deterministic=true idle_fails=true`. FlowRunner `DONE ok=true`
- **스크린샷:** 위 리뷰 절 5장
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓ · 회귀 ✓
- **알려진 한계·다음 목표로 미룬 것:**
  - 에디터가 켜진 동안 `Godot ... --headless --import`(에디터 모드)를 돌리면 godot-ai MCP 서버가 같이 죽었다. `uvx --from godot-ai==2.2.2 godot-ai --transport streamable-http --port 8000 --ws-port 9500`로 다시 띄우니 플러그인이 재접속했다. 새 SVG 임포트는 MCP `filesystem_manage(op="reimport")`로 하라.
  - `addons/saveflow_lite`, `saveflow_core` 폴더는 남아 있다(비활성). 지울지는 사람이 정한다.
  - 소행성 회피 타이밍은 0.3초 차이라 감각으로 느끼기 어렵다. 체감 난이도는 사람 플레이 테스트로 확인할 것.
