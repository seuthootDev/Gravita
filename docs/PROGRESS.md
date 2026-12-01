# 진행 상황

**상태:** DONE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** 없음 — PLAN T0~T9 완료. 다음 목표는 사람이 INBOX/PLAN으로 정한다

## 태스크 체크리스트
- [x] T0. 루프 문서 부트스트랩 — 2026-12-01
- [x] T1. SVG 에셋 킷 ⛳ — 2026-12-01 (사람 승인 완료)
- [x] T2. 코어 시스템 리팩터 — 2026-12-01
- [x] T3. 시작 화면 + 스테이지 선택 🔍 — 2026-12-01
- [x] T4. Stage 1 — 첫 궤도 — 2026-12-01
- [x] T5. Stage 2 — 달의 춤 — 2026-12-01
- [x] T6. Stage 3 — 연쇄 스윙바이 — 2026-12-01
- [x] T7. Stage 4 — 사건의 지평선 — 2026-12-01
- [x] T8. Stage 5 — 웜홀 릴레이 — 2026-12-01
- [x] T9. 마감 QA 🔍 — 2026-12-01

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- T9 완료 → PLAN 전체 완료(상태 DONE). 루프가 다시 돌지 않게 `loop/STOP`을 만들었다(커밋 안 함).
- 결과 문서 `docs/tasks/T9-qa.md`: 흐름 스크린샷 체크리스트, BACKLOG 분류표, 리뷰.
- Stage3 소행성 (867,218)→(53,-22): Goal 진입로를 가로지른다. 해법 [28,98] 그대로. danger 링 추가(프리팹, 새 에셋 `hazard_ring.svg` — 아래 승인 대기).
- FlowRunner가 Stage5→엔딩과 진행도 유지(`[FLOW] persisted ...`)까지 본다. 회귀: ReplayRunner 5개 WIN, FlowRunner ok=true.
- SaveFlow 오토로드 제거·saveflow_lite 비활성. 애드온 폴더는 남겼다(삭제는 사람 판단).
- ⚠ 에디터가 켜진 동안 헤드리스 `--import`(에디터 모드)를 돌리지 마라 — godot-ai MCP 서버가 죽었다. 새 에셋은 MCP `filesystem_manage(op="reimport")`. 죽었으면 T9 문서 "알려진 한계"의 uvx 명령으로 다시 띄운다.
- 헤드리스 게임 실행(`--path . res://...tscn`)은 문제없다.
- 다음 목표 후보(사람 결정): 소행성 타이밍 체감 플레이 테스트, 사운드(범위 밖), 6번째 이후 스테이지.

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)
- [T9] `assets/svg/space/hazard_ring.svg` — 소행성(위험물) 뒤 danger 점선 경고 링

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- (T9에서 모두 분류함 — `docs/tasks/T9-qa.md` "BACKLOG 분류")
- [T9] `addons/saveflow_lite`, `addons/saveflow_core` 폴더 삭제 여부(비활성 상태).
- [T9] Stage3 소행성 회피 타이밍(출발 0.3초 차)을 사람이 체감할 수 있는지 플레이 테스트.
