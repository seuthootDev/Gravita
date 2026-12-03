# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T11. 별 1개 + 저장 형식 + 화면 (10칸)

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
- [ ] T11. 별 1개 + 저장 형식 + 화면 (10칸) 🔍
- [ ] T12. Stage 1~5 별 배치 + 문서 정리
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
- 2026-12-03 T10 완료: 준비 단계 + Enter/"출발" 버튼 + `launch_frame`·`max_speed` export. 상세 `docs/tasks/T10-launch.md`.
- 리플레이 수치 1차와 동일(149/131/160/212/199), FlowRunner에 준비 단계 검사 추가(`ok=true`).
- T11 할 일: 별 1개 오브젝트 + 저장 형식(`cleared/star/best_fuel`) + 선택 화면 10칸. 원본 설계 `docs/superpowers/specs/2026-12-03-gravita-roadmap-design.md` 6절 "별 1개"·"스테이지 수 확장".
- T11 주의: `star_thresholds`·`stars_for()`·`stage_cleared(stars, ...)`·`UiKit.star_row`·FlowRunner `get_stars`가 1~3성 전제다. 함께 바꾼다. 별 Area는 출발 전 `win()`처럼 무시해야 한다(`launched` 확인).
- 별 SVG는 새 에셋 → 승인 스타일로 만들고 "에셋 선택 대기"에 올린다.
- HUD 준비 패널은 오른쪽 아래. Stage 6~10은 Ship·Goal을 그 모서리(x>690, y>570)에 두지 않는다.
- Godot 실행 파일: `C:\Users\user\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe`. 에디터가 켜져 있으면 headless `--import` 금지(규칙 15).

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)
- (없음) — [T9] `hazard_ring.svg`는 2026-12-03 사람 승인

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- (T9에서 모두 분류함 — `docs/tasks/T9-qa.md` "BACKLOG 분류")
- [T9] Stage3 소행성 회피 타이밍 체감 → T13 플레이 테스트 항목으로 옮김.
