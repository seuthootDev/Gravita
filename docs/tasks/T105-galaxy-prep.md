# T105. 은하 준비: 저장 키 은하 구분 + 은하 테마 데이터 🔍

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** 저장 파일의 모든 섹션을 은하 단위(`milkyway/stage1`, `milkyway/inventory`)로 나누고 옛 파일을 한 번 옮긴다. 배경·별·격자·UI 강조색을 테마 표 하나에서 읽는다(지금 값 = 우리은하, 화면 변화 없음). `STAGES`·`UNITS`를 은하 표로 묶을 수 있게 한다.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `GALAXIES` 표(id·이름·칸 범위·테마), `galaxy` 변수, `sec(name)` = `"<galaxy>/<name>"`. 모든 `_cfg` 읽기·쓰기가 `sec()`를 거친다. `load_progress()`가 `/` 없는 옛 섹션을 `milkyway/…`로 옮기고(1차 `stars` 옮기기는 그 뒤) 저장. `_ready`에서 별 배경 재질에 테마를 씌운다.
  - `scenes/core/GalaxyTheme.gd`(새, `class_name GalaxyTheme`) — 테마 표 `THEMES`(`milkyway` = 지금 값 그대로). UI 토큰(`ui_bg`·`ui_text`·`ui_muted`·`ui_dim`·`ui_accent`·`ui_peach`·`ui_grid`·`ui_line`)과 별 배경(`sky_top`·`sky_bottom`·`sky_star`).
  - `scenes/ui/UiKit.gd` — 색 상수가 `GalaxyTheme.MILKYWAY[...]`에서 온다(상수라 다른 스크립트의 `const X := UiKit.C_…`가 그대로 돈다).
  - `scenes/tests/FlowRunner.gd` — 디스크·`_cfg` 직접 접근을 `GameState.sec()`로, 은하 옮기기 검사 추가(옛 형식 cfg → 진행도·별·인벤토리·기록 남음, 옛 섹션 사라짐).
  - `tools/playstats.py` — `milkyway/stageN` 섹션을 읽는다(옛 형식도).
  - `docs/ARCHITECTURE.md` — 저장 키 규약.
- **접근 방법:**
  - 섹션 이름에 은하 접두사를 붙이는 방식(키 이름이 아니라). 섹션 안 키는 그대로라 코드 변경이 `sec()` 한 겹뿐이다. 은하가 늘면 `galaxy`만 바꾸면 진행도·인벤토리가 은하별로 따로 산다.
  - UI 색은 지금 `const`라서 런타임 테마 교체는 다음 은하 태스크 몫(그때 `static var`로). 지금은 값의 원본을 표 하나로 모으는 것까지 — 화면 변화 0이 수용 기준이다.
  - 별 배경 셰이더 기본값은 그대로 두고, `GameState._ready`가 공유 재질(`starfield_bg.tres`)에 테마 값을 `set_shader_parameter`로 씌운다(같은 값).
- **검증 방법:** checks.sh, FlowRunner ok=true(옮기기 검사 포함), 헤드리스 전체 리플레이 1~60 + objects WIN, 시작·선택·Stage1 준비·결과 전후 스크린샷 비교(픽셀 차이), 사람 저장 파일은 `_tmp`에 백업 후 테스트 끝에 되돌림.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷:
- 검토한 대안 → 추천안 → 이유:

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:**
- **스크린샷:**
- **DoD:**
- **알려진 한계·BACKLOG로 보낸 것:**
