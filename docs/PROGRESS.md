# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T13. 사람 플레이 테스트 준비 🧑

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
- [x] T10. 준비 단계 + 출발 버튼 + 스테이지별 속도 상한 🔍 — 2026-12-03
- [x] T11. 별 1개 + 저장 형식 + 화면 (10칸) 🔍 — 2026-12-03
- [x] T12. Stage 1~5 별 배치 + 문서 정리 — 2026-12-03
- [ ] T13. 사람 플레이 테스트 준비 🧑
- [ ] T14. Stage 6
- [ ] T15. Stage 7
- [ ] T16. Stage 8
- [ ] T17. Stage 9
- [ ] T18. Stage 10
- [ ] T19. 아이템 코어
- [ ] T20. 아이템 사용 화면 🔍
- [ ] T21. 2차 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- 2026-12-03 T12 완료: Stage1~5 씬에 `StarPickup`(해법 경로 위, 엔진 궤적 덤프로 고른 점). 좌표·이유는 각 `docs/stages/stageN.md` "별 위치·별 해법" 줄.
- 리플레이 수치 그대로(149/0.52 · 131/0.37 · 160/0.22 · 212/0.45 · 199/0.44), 모두 `star=true`, `DONE ... all_star=true`. FlowRunner `ok=true`(씬 별 사용으로 고침).
- 스크린샷 `docs/screenshots/T12-stage1~5-star.png`. Stage2·3 별은 중력권 점선 위에 걸침(검토 후 유지, 스테이지 문서에 이유).
- stage3.md 설계 절 무효 문장 삭제 완료.
- T13 할 일: `docs/tasks/T13-playtest.md` 체크리스트(PLAN T13 항목) + 사람이 적을 칸 + 실행 방법 한 줄. 마감 시 상태 `CHECKPOINT: T13 플레이 테스트 대기` + `loop/STOP`.
- 체크리스트에 "별 위치가 보이고 먹고 싶게 생겼는가", "Stage5 무추진도 별을 지나간다(기록은 Goal 도착 시만)"를 넣을 것.
- 에디터 로그에 `loop_sync.gd:72 Failed loading resource: star_pickup.svg` 1줄이 남아 있음(T11 SVG 생성 직후 것으로 보임, import 정상·게임 표시 정상). 다시 나오면 BACKLOG로.
- 엔진 궤적이 필요하면 ARCHITECTURE "솔루션 리플레이" 절의 덤프 방법을 쓴다.
- Godot 실행 파일: `C:\Users\user\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe`. 에디터가 켜져 있으면 headless `--import` 금지(규칙 15).

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)
- [T11] `assets/svg/space/star_pickup.svg` — 스테이지 별 오브젝트 (보기: `docs/screenshots/T11-star-pickup.png`, `scenes/tests/AssetPreview.tscn`)
- (참고) [T9] `hazard_ring.svg`는 2026-12-03 사람 승인

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- (T9에서 모두 분류함 — `docs/tasks/T9-qa.md` "BACKLOG 분류")
- [T9] Stage3 소행성 회피 타이밍 체감 → T13 플레이 테스트 항목으로 옮김.
