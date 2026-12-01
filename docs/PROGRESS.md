# 진행 상황

**상태:** ACTIVE  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T1. SVG 에셋 킷 ⛳

## 태스크 체크리스트
- [x] T0. 루프 문서 부트스트랩 — 2026-12-01
- [ ] T1. SVG 에셋 킷 ⛳
- [ ] T2. 코어 시스템 리팩터
- [ ] T3. 시작 화면 + 스테이지 선택 ⛳
- [ ] T4. Stage 1 — 첫 궤도
- [ ] T5. Stage 2 — 달의 춤
- [ ] T6. Stage 3 — 연쇄 스윙바이
- [ ] T7. Stage 4 — 사건의 지평선
- [ ] T8. Stage 5 — 웜홀 릴레이
- [ ] T9. 마감 QA ⛳

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- T0: 문서와 루프 체계만 만들었고 게임 코드는 그대로다. 태스크 문서는 `docs/tasks/_TEMPLATE.md`로 새로 만든다.
- 현재 모든 스프라이트는 루트의 `Gemini_Generated_Image_*.png` 아틀라스를 `region_rect`로 잘라 쓴다. 노란 배경은 `materials/atlas_key_remove.tres` 셰이더로 지우는데, 테두리가 남는 문제가 있다. T1에서 전부 SVG로 바꾼다.
- 아틀라스를 참조하는 곳:
  - `scenes/objects/**.tscn` 전부
  - `scenes/startScreen/StartScreen.tscn`
  - 확인 명령: `grep -rl Gemini_Generated scenes`
- 배경 `materials/starfield_bg.*`은 셰이더 별밭이고 아틀라스와 무관하다. 유지한다.
- 우주선 코드는 기수가 **+X(오른쪽)**을 향한다고 가정한다(`Vector2.RIGHT.rotated(rotation)`). 기존 스프라이트는 위를 향해 그려져 있어서 `rotation = 90°`로 보정했다. 새 SVG는 오른쪽을 향하게 그리고 회전 보정을 없앤다.
- 기본 뷰포트는 1152x648이다(project.godot에 display 설정이 없음).

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- [T0] `project.godot`의 `[autoload] SaveFlow`가 등록돼 있지만 쓰이지 않는다. T2에서 GameState로 대체할 때 제거할지 결정한다.
- [T0] `StartScreen.gd`의 Options 다이얼로그 — T3에서 제거한다.
