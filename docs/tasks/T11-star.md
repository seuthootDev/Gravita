# T11. 별 1개 + 저장 형식 + 화면 (10칸)

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 1차의 연료 별점(1~3)을 없애고, 스테이지마다 별 오브젝트 1개(먹고 Goal 도착 = 별)로 바꾼다. 저장은 `cleared/star/best_fuel`. 선택 화면 10칸, 클리어 패널·엔딩·ReplayRunner 출력을 맞춘다.
- **변경할 파일:**
  - `assets/svg/space/star_pickup.svg`(새 에셋), `scenes/objects/space_objects/StarPickup.tscn`+`StarPickup.gd`
  - `scenes/stages/StageBase.gd` — `star_collected`, `collect_star()`, 시그널 `stage_cleared(star: bool, fuel_ratio)`. `star_thresholds`·`stars_for` 삭제
  - `scenes/stages/stage1~5/StageN.tscn` — `star_thresholds` 줄 삭제
  - `scenes/core/GameState.gd` — `SLOT_COUNT=10`, `is_cleared/has_star/total_stars`, `record_clear(id, star, ratio)`, 옛 `stars` 키 이전(`load_progress()`)
  - `scenes/ui/UiKit.gd`(`star_row` → `star_icon`), `StageSelect.gd`(2줄×5), `HUD.gd`(클리어 패널), `Ending.gd`
  - `scenes/tests/ReplayRunner.gd`(`star=`, `all_star=`), `FlowRunner.gd`(10칸·저장 이전·별 먹고 실패)
  - `scenes/tests/AssetPreview.tscn` — star_pickup 추가
  - 문서: `loop/PROMPT.md` ③-7, `docs/stages/_TEMPLATE.md`, stage1~5.md "별 기준" 줄, ARCHITECTURE, ASSETS
- **접근 방법:**
  - 별 = Area2D(`collision_layer=0`, mask 1 = 우주선). `body_entered` → `stage.collect_star()`. StageBase가 `launched and not finished`일 때만 받는다(출발 전 무시, `launch()`의 겹침 재통지로 출발 순간 겹침도 처리). 먹으면 Sprite를 숨기고 `monitoring`을 끈다.
  - 별 실패·R: 기록은 `win()`에서만 한다. R은 씬 재로드라 별이 다시 보이고 `star_collected=false`로 돌아간다(공통 주의점 4).
  - 별 연출: `sim_mover`로 `sim_tick(t)`에서 천천히 회전 + 맥동(결정적, 규칙 6).
  - 저장 이전: `_ready`의 `load_progress()`가 섹션마다 `stars` 키가 있으면 `cleared = stars > 0`, `star = false`로 바꾸고 `stars`를 지운 뒤 저장한다(공통 주의점 3).
  - 엔딩은 마지막 칸(stage10) 클리어로만 간다. 지금은 Stage5 클리어 패널 첫 버튼이 "스테이지 선택"이 된다(의도). FlowRunner는 엔딩 화면을 `goto_ending()`으로 직접 연다.
  - 6~10칸 이름은 아직 없다 → `SLOT_NAMES`에 빈 문자열, 칸에는 번호 + 잠김/준비 중만.
- **검증 방법:** checks.sh, ReplayRunner(1~5 수치 T10과 같음, `star=false`, `all_star=false`), FlowRunner `ok=true`(이전·별 먹고 승리·별 먹고 실패·R 포함), 스크린샷 3장(선택·클리어·엔딩) 자체 리뷰.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: (마감 시)
- 검토한 대안 → 추천안 → 이유:

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **튜닝 값·수치:**
- **스크린샷:**
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**
