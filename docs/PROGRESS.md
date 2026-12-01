# 진행 상황

**상태:** CHECKPOINT: T1 승인 대기  <!-- ACTIVE | BLOCKED: <이유> | CHECKPOINT: T<n> 승인 대기 | DONE -->
**다음 태스크:** T2. 코어 시스템 리팩터 (T1 승인 후)

## 태스크 체크리스트
- [x] T0. 루프 문서 부트스트랩 — 2026-12-01
- [x] T1. SVG 에셋 킷 ⛳ — 2026-12-01 (승인 대기)
- [ ] T2. 코어 시스템 리팩터
- [ ] T3. 시작 화면 + 스테이지 선택 🔍
- [ ] T4. Stage 1 — 첫 궤도
- [ ] T5. Stage 2 — 달의 춤
- [ ] T6. Stage 3 — 연쇄 스윙바이
- [ ] T7. Stage 4 — 사건의 지평선
- [ ] T8. Stage 5 — 웜홀 릴레이
- [ ] T9. 마감 QA 🔍

## HANDOFF (직전 이터레이션 → 다음 이터레이션, 15줄 이내, 매번 통째로 교체)
- T1 완료, 사람 승인 대기(⛳). 승인 근거 스크린샷: `docs/screenshots/T1-assets.png`, `T1-stage2.png`. 승인되면 사람이 `loop/STOP`을 지운다.
- 아틀라스·키잉 셰이더·행성 프리팹 19개는 삭제됐다. 행성은 `Planet_{Rocky,Gas,Ringed,Volcanic,Ice,Toxic}` 6종.
- 크기 규약: `scale = 충돌 반경 / R_svg`. 표는 `docs/tasks/T1-assets.md`. 행성은 `body_radius` export 하나로 스프라이트·충돌을 같이 바꾼다.
- 우주선 스프라이트는 +X를 향하고 회전 보정이 없다. 불꽃은 `BoosterSprite`(flame.svg, (-31,0)).
- T2 주의: StageBase는 여전히 `$Planet` 하나만 중력 계산, `_process`+`Time.get_ticks_msec()`로 행성 흔들림. T2에서 `gravity_source` 그룹으로 바꾼다.
- T2 주의: `PlanetGravity.gd`는 `@tool`이다. 에디터에서 돌면 안 되는 로직은 `Engine.is_editor_hint()`로 막는다.
- 미사용 에셋(asteroid_b, star_on/off, lock, arrow, logo, goal)은 T2~T4에서 연결한다. AssetPreview 씬에서 볼 수 있다.

## 에셋 선택 대기 (사람이 몰아서 고름: `- [T<n>] 파일 — 용도`)

## BACKLOG (범위 밖 발견 사항: `- [발견 태스크] 내용`)
- [T0] `project.godot`의 `[autoload] SaveFlow`가 등록돼 있지만 쓰이지 않는다. T2에서 GameState로 대체할 때 제거할지 결정한다.
- [T0] `StartScreen.gd`의 Options 다이얼로그 — T3에서 제거한다.
- [T1] Goal이 아직 `GoalViz`(흰 원)다. T4에서 `ui/goal.svg`(scale 0.59)로 바꾼다.
- [T1] 불꽃 깜빡임 없음. T2 Ship 리팩터에서 물리 프레임 기반 scale/alpha 흔들림을 넣는다.
- [T1] 연료 ProgressBar가 기본 테마라 회색으로만 보인다. T2 HUD에서 교체한다.
- [T1] 타이틀이 Label 텍스트다. T3에서 `ui/logo.svg`로 바꾼다.
