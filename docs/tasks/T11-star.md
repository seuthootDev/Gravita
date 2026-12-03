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
- 스크린샷: [선택](../screenshots/T11-select.png) · [클리어](../screenshots/T11-clear.png) · [엔딩](../screenshots/T11-ending.png) · [별 오브젝트](../screenshots/T11-star-pickup.png)
- 선택 화면 배치: 10칸 가로 1줄(칸 ~100px, 이름 잘림) / 스크롤 / **5칸 × 2줄(168×150)** → 1152×648에 제목·총계·힌트와 함께 잘림 없이 들어가고 방향키 이동이 자연스럽다.
- 칸 상태 줄: 별 + "CLEAR" 글자 / 별만 / 체크 아이콘 → **별 1개 + 클리어했으면 초록 "CLEAR"** → 별 없이 클리어한 칸(지금 1~5 전부)도 클리어가 보인다. 새 아이콘 에셋이 필요 없다.
- 6~10칸 이름: 임시 이름 / **빈칸(번호 + 잠김·준비 중)** → 설계 전 이름을 지어 두면 T14~T18에서 문서와 어긋난다.
- 클리어 패널: 별 아이콘 + "별 획득!"(별색) / "별을 놓쳤습니다"(흐림), 그 아래 남은 연료, 더 작은 글씨로 최고 기록 → 별이 이번 판의 목표, 연료는 부차 기록이라는 위계가 보인다.
- 별 오브젝트: 금색 별(`star_on`과 같은 색) + 반투명 원 글로우 + 점선 링 → 초록 Goal(별 마크)과 색으로 확실히 구분된다. 테두리·헤일로 없음. 천천히 돌고 맥동(sim_time).
- 엔딩: "별 1 / 10" — 총계 아이콘과 같은 줄.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계 절의 파일 그대로. 추가로 `HUD._add_buttons`의 `await timer` → `timeout.connect(_arm_buttons)`(결과 0.4초 안에 R을 누르면 해제된 HUD에서 코루틴이 재개될 수 있어서). FlowRunner에 `_wait_reload(instance_id)`.
- **튜닝 값·수치:** 별 충돌 반경 16, SVG R_svg=18, scale 0.889. 맥동 ±6%·4 rad/s, 회전 0.6 rad/s. 선택 칸 168×150, 간격 16.
- **리플레이:** 149/0.52 · 131/0.37 · 160/0.22 · 212/0.45 · 199/0.44 (T10과 같음), 모두 `star=false`, `all_win deterministic idle_fails` true, `all_star=false`(T12에서 true가 돼야 함).
- **FlowRunner:** `ok=true`. 공통 주의점 3(1차 저장 → cleared, 별 없음, 해금 유지, best 유지, `stars` 키 삭제), 4(출발 전 별 무시·출발 시 먹음·실패 시 기록 없음·R 직후 초기화), 시험용 별로 Stage1 별 획득·저장 확인. 두 번 실행해 진행도 유지 확인.
- **디버깅 메모:** 에디터 실행 중 스크립트 오류가 나면 디버거가 게임을 멈추고 `logs_read`에 아무것도 안 나온다(화면이 같은 프레임에 멈춤). 이때 콘솔 실행 파일로 `--path . --headless <씬>`을 `timeout 60`으로 돌리면 `SCRIPT ERROR`가 보인다(`--import`가 아니라 규칙 15와 무관).
- **스크린샷:** 위 4장. 대표 `docs/screenshots/T11-select.png`.
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓ · 회귀 ✓
- **알려진 한계·BACKLOG로 보낸 것:** 지금은 엔딩에 갈 수 없다(stage10이 없음, PLAN대로). Stage 1~5 별 배치는 T12.
