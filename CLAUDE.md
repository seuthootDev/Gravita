# Gravita — 에이전트 진입점

중력 스윙바이 2D 물리 퍼즐 게임 (Godot 4.7, GDScript).
이 저장소는 **루프 엔지니어링**으로 개발한다. 대화 기억이 아니라 **파일이 유일한 맥락**이다.

## 너가 누구인지 먼저 판단하라
- **루프 바퀴**(headless, "Read loop/PROMPT.md" 지시를 받음)라면 `loop/PROMPT.md`를 그대로 따른다.
- **사람과 대화하는 세션**이라면 아래 문서를 맥락으로 쓰되, 루프 태스크를 임의로 진행하지 않는다.
  - 사람이 내린 지시가 루프에 영향을 주면 `docs/feedback/INBOX.md`에 적거나, PLAN·PROGRESS를 고치고 따로 커밋한다.

## 문서 지도
| 파일 | 역할 | 갱신 빈도 |
|---|---|---|
| `loop/PROMPT.md` | 루프 지시서: 합격 기준, 읽을 문서, 규칙과 근거, 순서, 커밋, QA | 규칙이 늘 때 |
| `docs/feedback/INBOX.md` | 사람 → 루프 지시. 루프가 가장 먼저 처리한다 | 수시 |
| `docs/PROGRESS.md` | 상태, 다음 태스크, HANDOFF, BACKLOG | 매 바퀴 |
| `docs/PLAN.md` | 전체 목표, 게임 규칙, 태스크 T0~T9 | 거의 고정 |
| `docs/ARCHITECTURE.md` | 코드 구조와 규약 | 규약이 바뀔 때 |
| `docs/RULES.md` | 규칙 이력표: 규칙·생긴 날·적용 구간·종류(품질/난이도 곡선)·검사 | 규칙이 생기거나 바뀔 때 |
| `docs/GIMMICKS.md` | 기믹 이름 사전: 구현됨·계획됨·강화판 후보·보기 요소·버림 | 기믹이 늘거나 바뀔 때 |
| `docs/RELEASE.md` | 출시 결정(스팀 $1.99·GitHub 무료), 라이선스, 출시 전 체크리스트 | 출시 결정이 바뀔 때 |
| `docs/solutions/`, `README.md`, `docs/readme/` | 공개용 문서(13개 언어, 스테이지별 해답). `tools/solutions/build_docs.py`가 만든다 | 해답이나 소개 글이 바뀔 때 |
| `docs/ASSETS.md` | SVG 아트 가이드, 필수 에셋 목록 | 에셋 규약이 바뀔 때 |
| `docs/tasks/`, `docs/stages/` | 태스크별 설계와 구현 결과 | 해당 태스크 |
| `loop/checks.sh` | 기계 검사 (`bash loop/checks.sh`) | 반복된 실수가 생길 때 |

## 도구
- Godot 에디터는 `godot-ai` MCP로 제어한다: `editor_state`, `project_run`, `logs_read`, `editor_screenshot` 등.
- MCP는 **에디터가 켜져 있어야** 동작한다.
- `addons/loop_sync`는 루프가 파일로 고친 씬을 에디터에 자동으로 다시 불러오는 플러그인이다. 사람이 자리에 없어도 "modified outside Godot" 창을 처리한다.
- 루프 실행·정지 방법은 `docs/LOOP.md`에 있다.
