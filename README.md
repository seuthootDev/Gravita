# Gravita

연료가 부족한 우주선을 행성·위성·블랙홀의 중력에 태워 목표 지점까지 보내는 2D 물리 퍼즐 게임입니다. Godot 4.7로 만듭니다.
**조작:** `Enter` 출발 · `Space` 또는 마우스 왼쪽 버튼 추진 · `R` 재시작 · `Esc` 메뉴 (Enter 출발은 T10부터)

## 자율 개발 루프
한 바퀴마다 **새 headless Claude Code 세션**을 열고, `loop/PROMPT.md`를 따라 태스크 하나를 처리합니다. 바퀴 사이에 대화는 이어지지 않습니다. 기억은 파일에만 남습니다.

### 전제
- **Godot 에디터로 이 프로젝트를 열어 두어야 합니다.** 루프는 `godot-ai` MCP로 실행과 스크린샷을 검증하는데, 에디터가 꺼져 있으면 바퀴가 BLOCKED로 멈춥니다.
- `claude` CLI와 Git for Windows(bash)가 설치되어 있어야 합니다.

### 켜기 / 끄기 / 상태
```powershell
# 켜기 (새 창에서 돌림 — 이 터미널이 묶이지 않음)
Start-Process powershell -ArgumentList '-ExecutionPolicy Bypass -NoExit -File loop\loop.ps1'

# 정해진 바퀴만 돌리기 (예: 2바퀴, 현재 창에서)
powershell -ExecutionPolicy Bypass -File loop\loop.ps1 -Rounds 2

# 끄기 — 지금 바퀴를 마치고 멈춤
New-Item loop\STOP -ItemType File

# 다시 켜기 전에 STOP 제거
Remove-Item loop\STOP

# 상태
Get-Content docs\PROGRESS.md -TotalCount 4     # 상태 / 다음 태스크
Get-Content logs\loop.log -Tail 20              # 바퀴별 요약 (비용, 턴, 결과 보고)
git log --oneline -10                           # 바퀴별 커밋
```

**발열 대비:** 루프가 도는 동안 CPU 터보부스트를 끄고(전원 설정 "프로세서 성능 강화 모드" = 사용 안 함, 끝나면 "적극적"으로 되돌림), 바퀴마다 1초 간격으로 CPU 온도를 읽어 `logs/loop.log`에 남긴다. 85°C에 닿은 때와 75°C로 식은 때, 그리고 바퀴별 최고 온도를 적는다(기록만 하고 다른 조치는 하지 않음). 이 노트북(Ryzen 7 8845HS)에서는 "최대 프로세서 상태"를 99%·60%로 낮춰도 클럭이 내려가지 않았고, 터보를 끄는 것만 효과가 있었다. 숫자는 `loop/env.ps1`의 `$LoopBoostMode`·`$LoopHotC`·`$LoopCoolC`·`$LoopTempPollSeconds`. numba 시뮬 스레드는 `$LoopNumbaThreads`(12)를 `NUMBA_NUM_THREADS`로 넘긴다(CPU 임계 100°C에서 펌웨어가 전원을 끊음).

**조용한 게임 창(2026-12-19):** 루프가 도는 동안 `loop/LOOP_ACTIVE`(루프 PID)가 생기고, 그동안 에디터에서 띄운 게임은 소리 끔·포커스 안 뺏음(사람이 직접 실행해도 같음 — 소리가 필요하면 그 파일을 지운다). 루프가 끝나면 지워지고, 잘려 남아도 PID가 죽었으면 무시된다.

### 루프가 스스로 멈추는 경우 (`loop/STOP` 생성)
| 상황 | PROGRESS 상태 | 사람이 할 일 |
|---|---|---|
| 🧑 플레이 테스트 체크포인트 | `CHECKPOINT: T<n> 플레이 테스트 대기` | 직접 플레이하고 결과를 INBOX에 적은 뒤, 상태를 `ACTIVE`로 바꾸고 STOP 삭제 |
| 에디터 미연결 등 환경 문제 / 남은 태스크가 모두 사람 결정에 걸림 | `BLOCKED: <이유>` | 원인 해결(또는 INBOX에 답) 후 상태 `ACTIVE`, STOP 삭제 |
| 바퀴가 연속 2번 비정상 종료 | (변경 없음) | `logs/` 확인 |
| 전체 완료 | `DONE` | — |

에셋 선택으로는 멈추지 않는다(2026-12-11 사람 결정). 루프가 후보를 만들어 추천안을 바로 적용하고, 후보·이유·바꾸는 법을 `docs/ASSETS.md` "사람 선택 대기(나중에)"에 쌓는다. 사람은 편할 때 보고 다른 후보로 바꾸라고 INBOX에 적는다.

### 루프에 지시하기
`docs/feedback/INBOX.md`의 "미처리" 아래에 한 줄을 적습니다. 다음 바퀴가 가장 먼저 처리합니다.

### 설정
`loop/env.ps1`에서 모델, 바퀴당 최대 턴, 바퀴당 비용 상한, 바퀴 사이 대기, 최대 바퀴 수, 권한 모드를 정합니다.
**최대 턴 수는 첫 바퀴들의 로그를 보고 조정하세요.**

## 파일 구조
| 경로 | 내용 |
|---|---|
| `loop/PROMPT.md` | 루프 지시서 (합격 기준, 읽을 문서, 규칙+근거, 순서, 커밋, QA) |
| `loop/loop.ps1`, `loop/env.ps1` | 루프 본체, 설정 |
| `loop/checks.sh` | 기계 검사 |
| `docs/PLAN.md` | 전체 계획 (1차 T0~T9 완료, 2차 T10~T21) |
| `docs/PROGRESS.md` | 진행 상태, HANDOFF, BACKLOG |
| `docs/feedback/INBOX.md` | 사람 → 루프 지시 |
| `docs/ARCHITECTURE.md`, `docs/ASSETS.md` | 코드 규약, SVG 아트 가이드 |
| `docs/tasks/`, `docs/stages/` | 태스크·스테이지별 설계와 결과 |
| `logs/` | 바퀴별 stream-json 로그 + `loop.log` 요약 (git 제외) |
