# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T12. Stage 1~5 별 배치 + 문서 정리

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
- 2026-12-03 T11 완료: `StarPickup.tscn`(별 1개), 저장 `cleared/star/best_fuel`(+1차 `stars` 이전), 선택 10칸(5×2), 클리어 패널·엔딩 "별 n / 10". 상세 `docs/tasks/T11-star.md`.
- 리플레이 수치 T10과 같음, 모두 `star=false`, `DONE ... all_star=false`. FlowRunner `ok=true`.
- T12 할 일: Stage 1~5 씬에 `StarPickup` 인스턴스를 해법 궤적 위에 놓아 리플레이가 `star=true`, `all_star=true`가 되게 한다. 해법은 바꾸지 않는다. 궤적은 `tools/stage_sim/`으로 뽑는다.
- T12 별 위치 제약: 첫 화면에 보이고, HUD(왼쪽 위 제목·연료, 오른쪽 아래 준비 패널 x>690,y>570)·Goal과 겹치지 않게. 별 충돌 반경 16.
- 별은 출발 전에는 먹히지 않는다. 출발 위치에 겹쳐 두면 출발 순간 먹힌다(`launch()` 겹침 재통지).
- `docs/stages/stage1~5.md`의 "별 위치·별 해법" 줄이 T12 자리 표시다. stage3.md 설계 절의 무효 문장도 지운다(로드맵 설계 6절 단계 2).
- 에디터 실행 중 스크립트 오류는 게임을 조용히 멈춘다 → 콘솔 exe `--headless <씬>`을 `timeout`으로 돌려 오류를 본다(T11 문서 "디버깅 메모").
- Godot 실행 파일: `C:\Users\user\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe`. 에디터가 켜져 있으면 headless `--import` 금지(규칙 15).

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)
- [T11] `assets/svg/space/star_pickup.svg` — 스테이지 별 오브젝트 (보기: `docs/screenshots/T11-star-pickup.png`, `scenes/tests/AssetPreview.tscn`)
- (참고) [T9] `hazard_ring.svg`는 2026-12-03 사람 승인

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- (T9에서 모두 분류함 — `docs/tasks/T9-qa.md` "BACKLOG 분류")
- [T9] Stage3 소행성 회피 타이밍 체감 → T13 플레이 테스트 항목으로 옮김.
