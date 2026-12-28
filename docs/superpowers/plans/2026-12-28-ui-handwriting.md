# 손글씨 UI 구현 계획

> 실행: superpowers:executing-plans(이 세션에서 직접). 체크박스로 진행을 표시한다.

**Goal:** 메뉴·선택·플레이·결과·도감 화면을 타이틀과 같은 손글씨 스타일로 바꾼다.

**Architecture:** `UiKit`의 글자·버튼·패널 헬퍼를 손글씨로 바꾸면 모든 UI 화면이 함께 바뀐다. 그 위에서 화면별 배치만 고친다. 조작·아이템·결과 계산 코드는 그대로 쓴다.

**Tech Stack:** Godot 4.7 GDScript, Python fontTools(`tools/fonts/subset.py`)

**Spec:** `docs/superpowers/specs/2026-12-28-ui-handwriting-design.md`

## Global Constraints
- 연료 고리 없음. 연료는 왼쪽 위 선만.
- 물리·입력·해법·저장 형식·스테이지 배치·게임 속 그림은 그대로.
- 새 화면 글자 = 번역 키 + 13개 언어. 라이선스 전문은 고딕.
- 선·테두리는 모양 고정, 값이 바뀔 때만 다시 그린다. Stage 150 물리 틱 ≤ 지금(약 5ms).
- HUD 왼쪽 위 묶음은 x 370, y 100 안쪽.
- 테스트는 따로 둔 저장 폴더(`APPDATA`)에서만. 푸시하지 않는다.

## Review Focus
- 다른 언어 화면에 남은 한국어 글자 → `hand_ko`로 보인다(네모 없음).
- 이름이 긴 언어(러시아어·독일어)의 버튼·단원 이름 → 잘리거나 겹치지 않는다.
- Goal이 구석에 있는 판의 결과 쪽지 → Goal·궤적 끝을 가리지 않는다.
- 단원 보상 + 구조 보상이 함께 나오는 쪽지 → 화면 밖으로 넘치지 않는다.
- 단원 1(10칸)과 잠긴 단원의 선택 화면 → 이름이 겹치지 않고 점이 눌린다.

## Task 1: 공통 스타일
**Files:** `tools/fonts/subset.py`, `scenes/ui/UiKit.gd`, `scenes/core/GalaxyTheme.gd`, 새 `scenes/ui/HandBox.gd`·`BrushBar.gd`, `scenes/ui/Licenses.gd`·`Credits.gd`(본문 = `plain_label`), 글꼴
**Produces:** `UiKit.hand_font(key := "") -> FontVariation`, `UiKit.hand_size(size: int) -> int`, `UiKit.plain_label(text, size, color, centered) -> Label`, `UiKit.hand_box(fill, border, width := 2.0, pad := 0) -> HandBox`, `UiKit.C_SEL`(피치), `BrushBar.value: float`(0~1)·`BrushBar.color: Color`
- [x] `subset.py`: 손글씨 = 그 언어 칸 전체(ko는 게임 글자 전체). 원본에 없는 글자는 `tools/fonts/hand_missing.txt`에 적고, `--check`는 목록에 없는 빠진 글자만 실패로 본다
- [x] 고딕 한중일 굵기 400, 손글씨 fallback = `hand_ko` → 고딕
- [x] `label`·`title_label`·`mono_label`·`caps_label`·`style_button`·`panel_box`를 손글씨로
- [x] `subset.py --check` = OK, 화면 캡처, 커밋

## Task 2: 플레이 화면
**Files:** `scenes/ui/HUD.gd`(위쪽 묶음·아이템 칸·층 표시), `LaunchButton.gd`, `strings.csv`
- [x] 왼쪽 위 = 번호·이름 / 연료 `BrushBar` + 초 / 열기 `BrushBar` + %. 속도·비행 줄 삭제
- [x] 아이템 칸·접기 버튼·출발 버튼 모양. 동작 코드는 그대로
- [x] Stage 1·4·6·44·63·150 캡처, FlowRunner의 아이템·가림 검사 통과, 커밋

## Task 3: 결과 쪽지
**Files:** `HUD.gd`(`_open_panel`~`_add_buttons`), `ResultTrail.gd`, `strings.csv`
**Produces:** `ResultTrail.panel_corner(panel: Vector2) -> Vector2`(쪽지 왼쪽 위 자리; Goal·궤적 끝을 덮지 않는 구석 중 궤적이 가장 짧게 겹치는 곳)
- [x] 클리어·실패 내용은 설계 5절. `궤적 보기` 버튼 = V와 같은 동작
- [x] 별 있음/없음, 보상 + 구조, 실패 캡처. FlowRunner의 첫 버튼 "다음 스테이지" 유지, 커밋

## Task 4: 스테이지 선택
**Files:** `scenes/ui/StageSelect.gd`, `scenes/tests/FlowRunner.gd`(단원 목록 클릭 → 점 클릭)
- [x] 목록·정보 패널 삭제, 지도 확대, 점 29개, 출발 버튼 + 기록 한 줄. `page`·`set_page`·`_cells`·`_unit_label`은 유지
- [x] 단원 1·12·29 + 러시아어 캡처, 커밋

## Task 5: 메뉴·도감·라이선스와 마무리
**Files:** `StartScreen.gd`, `RescueBook.gd`, `Licenses.gd`, `ObsBackdrop.gd`, `docs/ARCHITECTURE.md`, `docs/RULES.md`
- [x] 메뉴 고른 줄 = 피치 + 우주선. 13개 언어 캡처
- [x] `loop/checks.sh` PASS, FlowRunner ok=true, 리플레이 그대로, Stage 150 틱 측정, 커밋
