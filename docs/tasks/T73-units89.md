# T73. 50칸 + 선택 화면 5페이지

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 칸 50개·엔딩 = Stage 50 뒤, 선택 화면 5페이지(5페이지 제목 = 단원 8 · 41–45, 단원 9 · 46–50), Stage 40 클리어 = "스테이지 선택" → 5페이지(칸 41 "준비 중"). 리플레이 1~40 그대로, FlowRunner ok=true.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `SLOT_COUNT` 50, `SLOT_NAMES` 40번째 = "하늘길 끝"(T70에서 빠짐, 선택 화면 이름 빈칸) + 41~50 빈 이름, `UNITS` 8(41~45)·9(46~50). 주석 "마지막 칸 stage50".
  - `scenes/ui/StageSelect.gd` — `UNIT_NAMES` 8 "바람의 길"·9 "번개의 탑", `UNIT_SHAPES` 8·9(1~7과 다른 모양: 8 = 바람에 흐르는 완만한 S자, 9 = 번개 지그재그).
  - `scenes/tests/FlowRunner.gd` — 50칸·5페이지 검사(4페이지 = 단원 6·7 이제 플레이 가능, 5페이지 = 단원 8·9 · 41~50 비활성, 마지막 페이지에서 E 무시), "final stage is stage50".
  - `loop/checks.sh` C8 — 1~50(41~45 = T75~T79, 46~49 = T81~T84, 50 = T86).
  - 문서: ARCHITECTURE(칸 50, 단원 8·9, stage50 엔딩), PROGRESS.
- **접근 방법:** T57과 같다. `StageSelect`·`HUD`·`Ending`·`StartScreen`은 `SLOT_COUNT`·`UNITS`에서 계산 → 코드 무변경 예상. HUD 클리어 패널은 `has_next_stage` → `is_final_stage` → "스테이지 선택" 순서라 Stage 40 클리어는 자동으로 "스테이지 선택" → 5페이지.
- **검증 방법:** checks.sh, 헤드리스 ReplayRunner 1~40 + objects DONE 전부 true, 에디터 FlowRunner `DONE ok=true`, 선택 화면 5페이지·4페이지(칸 40 이름) 스크린샷, 단원 목록 9줄이 넘치지 않는지.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (마감 시 작성)

## 구현 결과 (마감 시 작성)
- (마감 시 작성)
