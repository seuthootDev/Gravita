# 보상 · 황도 12궁 · 꾸미기 구현 계획

> **For agentic workers:** superpowers:executing-plans로 이 세션에서 순서대로 한다(사람: "그 순서대로 하자, 다 되면 사진과 함께 보고"). Steps use checkbox (`- [ ]`).

**Goal:** 구조 보상을 바꾸고, 황도 12궁·수집품 화면·스킨·펫을 넣는다.
**Architecture:** `core/`의 표(`Rescues`·`Zodiac`·`Skins`)가 원본이고 `GameState`가 저장·조건을, `StageBase`가 판정을, UI가 표시를 맡는다. 스테이지 씬은 고치지 않는다.
**Tech Stack:** Godot 4.7.2, GDScript.
**Spec:** `docs/superpowers/specs/2026-12-28-rewards-zodiac-skins-design.md`

## Global Constraints
- 물리·저장된 해법·별 판정·리플레이 결과를 바꾸지 않는다. `GameState.replay_mode`면 스킨·펫·별자리 저장 없음.
- 새 글자는 `strings.csv` 13개 언어 + `tr()`. 바꾼 뒤 `tools/fonts/subset.py`와 `--import`.
- 전체 스테이지 수를 드러내지 않는다. 자동으로 입히지 않는다.
- 시험은 따로 둔 저장 폴더(`APPDATA`)에서만. 커밋은 `main`에 경로를 정해서, 푸시 없음(이 저장소의 방식).

## Review Focus
- 별자리를 찾은 같은 프레임에 충돌·맵 밖·Goal이 겹침 → 찾기가 이기고 결과는 하나만 난다.
- 카드가 뜬 채 R·Enter·Esc·클릭 → 한 번만 전환한다.
- 이미 찾은 별자리를 다시 지남 → 멈추지 않는다.
- 옛 저장(새 키 없음)·조건이 안 되는 스킨이 저장된 파일 → 기본 모습으로 뜬다.
- 가스 구름·빙결·렌즈 복제 상에서도 스킨이 원래 숨김·위치 규칙을 따른다.

---

### Task 1: 구조 보상
**Files:** Modify `scenes/core/Rescues.gd`, `scenes/core/GameState.gd`(`record_rescue`), `scenes/ui/HUD.gd`(`_rescue_row`), `scenes/ui/RescueBook.gd`(`_show_info`), `scenes/tests/FlowRunner.gd`(`_check_rescue`), `docs/tasks/INBOX-unit-rewards.md`
**Interfaces:** Produces `Rescues.ITEM_N := 2`, `Rescues.BONUS_N := 1`.
- [x] 새 빠른 시험 `scenes/tests/RewardRunner.tscn`에 `_rescue_table()`을 먼저 쓴다: 12칸 합계 = 연료 6·보호막 6·역중력 6·강화 5·제거 5·무효 4·약화 4, `record_rescue("stage71")` 뒤 역중력 2·보호막 1, 다시 불러도 그대로. 실패 확인.
- [x] 표와 개수를 넣고 통과 확인. FlowRunner 기대값도 개수로.
- [x] 커밋.

### Task 2: 황도 12궁 (판정·모습·카드)
**Files:** Create `scenes/core/Zodiac.gd`, `scenes/objects/space_objects/ZodiacSpot.gd`; Modify `GameState.gd`, `StageBase.gd`, `HUD.gd`, `strings.csv`; Test `RewardRunner.gd` + `docs/tasks/zodiac-reach.json`
**Interfaces:** Produces `Zodiac.LIST`(key, stage, at, stars, lines), `Zodiac.index_of(stage_id) -> int`, `Zodiac.draw_glyph(canvas, key, center, size, color)`; `GameState.has_sign(id) -> bool`, `record_sign(id)`, `sign_count() -> int`; `StageBase.sign_found(index: int)` 시그널, `ZodiacSpot.reveal()`.
- [x] 시험: 12곳 모두 저장된 조작으로 닿으면 저장되고 `finished`이며 실패·클리어 시그널 없음 / 저장된 일반·별 해법으로는 안 닿음 / 이미 찾았으면 안 멈춤 / 리플레이는 저장 안 함. 실패 확인.
- [x] 구현, 통과 확인, 스크린샷, 커밋.

### Task 3: 수집품 화면 (탭 셋)
**Files:** Create `scenes/ui/ZodiacBook.gd/.tscn`; Modify `RescueBook.gd`, `StartScreen.gd`, `UiKit.gd`(탭 줄), `GameState.gd`(씬 전환), `FlowRunner.gd`
**Interfaces:** Produces `UiKit.collection_tabs(parent, current: int)`, `GameState.goto_zodiac_book()`, `goto_dress()`.
- [x] 시험: 안 열린 스테이지의 힌트와 번호는 "???", 열린 것은 힌트만, 찾은 것은 번호까지. 실패 확인 → 구현 → 스크린샷 → 커밋.

### Task 4: 스킨과 꾸미기 화면
**Files:** Create `scenes/core/Skins.gd`, `scenes/objects/ship/ShipAura.gd`, `scenes/ui/ShipDress.gd/.tscn`, `assets/svg/ship/hull_2.svg`, `hull_3.svg`, `flame_blue.svg`, `flame_violet.svg`, `flame_white.svg`, `flame_gold.svg`; Modify `Ship_Player.gd`, `Credits.gd`, `HUD.gd`, `StageSelect.gd`, `StartScreen.gd`, `GameState.gd`
**Interfaces:** Produces `Skins.HULLS/FLAMES`(id, tex, stars), `GameState.skin(part) -> String`(잠겼으면 기본), `set_skin(part, id)`, `is_skin_open(part, id)`, `take_unlock_notice() -> Array[String]`, `skin_need_text(part, id) -> String`.
- [x] 시험: 29/30·59/60·89/90·119/120·149/150 경계, 11/12궁, 잠긴 스킨이 저장돼 있으면 기본, 알림은 한 번만, 다음 별 조건만 숫자, 150은 Stage 150 전엔 "???", 리플레이는 기본 그림. 실패 확인 → 구현 → 스크린샷 → 커밋.

### Task 5: 펫
**Files:** Create `scenes/objects/ship/Pet.gd`; Modify `StageBase.gd`, `Skins.gd`, `ShipDress.gd`, `HUD.gd`(게이지 칸), `BrushBar.gd`
**Interfaces:** Produces `StageBase.pet_roll(kind: String) -> bool`(스테이지 + 시도 횟수 시드), `PET_BLOCKS`.
- [x] 시험: 같은 시드 = 같은 결과, 4000번 굴려 35%·25%에서 ±3%p, 성공은 한 판에 한 번, 막는 사유 6개만, 아이템 보호막 먼저, 리플레이·미장착이면 없음. 실패 확인 → 구현 → 스크린샷 → 커밋.

### Task 6: 마무리
- [x] FlowRunner 단독 실행, `loop/checks.sh`, 저장된 해법 전체 재생이 이전과 같음, Stage 150 물리 틱 비교.
- [x] ARCHITECTURE·PLAN·ASSETS 갱신, 임시 파일(`_tmp/zod_*`) 정리.
- [x] 새 눈으로 전체 검토 1회 → 고침 → 사진을 넣은 HTML 보고서.
