# INBOX 2026-12-14. 출시 빌드에서 개발 도구(godot_ai MCP 런타임·loop_sync) 빼기

> 원본 요구 = `docs/feedback/INBOX.md` 2026-12-14 "출시 빌드에서 개발 도구 빼기". 앞 작업 = `docs/tasks/INBOX-export.md`. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 내보낸 pck에 `addons/godot_ai/*`·`addons/loop_sync/*` 파일 0개, 내보낸 게임에 autoload `_mcp_game_helper` 없음(누락 오류 0, 스모크 ok). 에디터·루프에서는 지금처럼 동작(`project.godot` autoload 그대로).
- **변경할 파일:**
  - `addons/release_strip/plugin.cfg`·`plugin.gd`·`export_plugin.gd` (새) — EditorPlugin이 EditorExportPlugin 하나를 등록.
    - `_export_begin`: `autoload/_mcp_game_helper`가 있으면 값·순서를 기억하고 **메모리에서만** `ProjectSettings.clear`(저장 안 함) → 내보내기가 쓰는 `project.binary`에 그 autoload가 안 들어감.
    - `_export_file`: `res://addons/godot_ai/`·`res://addons/loop_sync/`·`res://addons/release_strip/` 아래면 `skip()`.
    - `_export_end`: 기억한 값·순서·basic 표시를 되돌림(저장 안 함 — 디스크 `project.godot`은 처음부터 안 바뀜).
  - `export_presets.cfg` — exclude_filter를 `addons/godot_ai/*, addons/loop_sync/*, addons/release_strip/*`로 넓힘(플러그인과 이중으로).
  - `project.godot` — `editor_plugins/enabled`에 release_strip 추가(MCP `settings_set` — 에디터 메모리·디스크 같게. 켜진 에디터는 다음 시작 때 불러옴 → 확인은 저장소 밖 복사본 헤드리스 내보내기로).
  - `loop/checks.sh` C18 — 옛 "godot_ai runtime 빼지 마라"를 뒤집음: exclude에 `addons/godot_ai/*`·`addons/loop_sync/*`가 있고, release_strip 플러그인이 켜져 있고 `_mcp_game_helper`를 지우는 줄이 있는지.
  - `docs/RELEASE.md` 4절 한 줄 · `docs/ARCHITECTURE.md` 내보내기 줄 · `docs/RULES.md` C18 줄.
- **접근 방법:** INBOX 추천안(EditorExportPlugin). autoload 경로만 빈 스텁으로 바꾸는 안은 pck에 godot_ai 파일 1개가 남아 ② "0개"를 못 지켜 버림. feature 태그 덮어쓰기(`autoload/x.template`)는 autoload 목록에 적용되는지 불확실해 버림.
- **검증 방법:** INBOX-export와 같은 방식 — 저장소 밖 복사본(`%TEMP%/gravita_strip/`, godot_ai·loop_sync 에디터 플러그인 끔, release_strip 켬)에서 `--headless --export-pack` → pck 파일 목록에 `addons/godot_ai`·`loop_sync`·`release_strip` 0개 · pck의 `project.binary`에 `_mcp_game_helper` 없음 → 엔진 `--main-pack`으로 FlowRunner 스모크 `ok=true`·autoload 오류 0 · 복사본 `project.godot`이 내보내기 뒤에도 autoload를 가짐(되돌림 확인). checks 통과.

## 리뷰와 추천
- 스크린샷: `docs/screenshots/INBOX-release-strip-dev.png`(에디터에서 실행한 메뉴 — MCP 캡처가 그대로 됨 = 개발 중 autoload 살아 있음). 내보낸 쪽은 화면 변화가 없어 파일 목록·로그로 확인.
- 방법: autoload 경로만 빈 스텁 → pck에 godot_ai 파일 1개 남음(② 위반) · feature 태그 덮어쓰기 → autoload 목록 적용 불확실 · **EditorExportPlugin(INBOX 추천)** → 디스크 `project.godot`을 안 건드리고 내보내기 동안만 메모리에서 숨김.
- 플러그인 켜기: 파일 직접 고침 vs **MCP `settings_set`** → 에디터 메모리와 디스크가 같아 나중 저장이 되돌리지 않음.
- 확인 자리: INBOX-export와 같게 **저장소 밖 복사본**(③-15, 복사본은 godot_ai·loop_sync 에디터 플러그인 끔·release_strip 켬).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `addons/release_strip/`(plugin.cfg·plugin.gd·export_plugin.gd) · `project.godot` 에디터 플러그인 목록에 release_strip · `export_presets.cfg` exclude = `addons/godot_ai/*, addons/loop_sync/*, addons/release_strip/*`(옛 godot_ai 하위 네 폴더 대신) · checks C18 뒤집음(세 애드온 제외 + 플러그인 켜짐 + autoload 숨김 줄 + `project.godot`에 autoload 남음) · RELEASE 4절 한 줄 · ARCHITECTURE 내보내기 줄 · RULES C18 줄.
- **수치(복사본 `%TEMP%/gravita_strip`, `--headless --export-pack`):** pck 41.5MB · 파일 1010개(앞 1030 → godot_ai runtime·utils 20개 빠짐) · `addons/` 아래 = curved_lines_2d 208·easystatemachine 23뿐 · 번역 13 · `project.binary`에 `_mcp_game_helper` 없음(GameState·Audio 있음) · 내보낸 뒤 복사본 `project.godot`에 autoload 그대로.
- **스모크:** 출시 pck `--main-pack --quit-after 600` 오류 0(종료 때 ObjectDB 누수 경고 2 — 엔진 종료 메시지) · 테스트 넣은 pck(같은 플러그인, `scenes/tests`만 넣음)로 FlowRunner `DONE ok=true`, DONE 앞 오류 0(약 4분 50초) · 사람 저장 파일 백업 → 복원(cmp 같음) · 에디터 실행: `[godot_ai game_helper] registered mcp capture`, 에디터 로그 0.
- **pck 목록 보는 법:** `_tmp/pcklist.py`(커밋 안 함) — GDPC v3: 머리 뒤 `dir_offset`(u64) → 파일 수 → (경로 길이·경로·offset·size·md5·flags). 필요하면 `tools/`로 옮길 것.
- **DoD:** 검사 ✓ · 실행 ✓(pck + 에디터) · 스크린샷 ✓ · 리플레이 - · 회귀 -(게임 코드 안 바꿈)
- **알려진 한계:** 지금 켜져 있는 에디터는 release_strip을 **다음 시작 때** 불러온다(설정은 저장됨) — 그 전에 에디터에서 내보내면 autoload가 남아 빌드가 없는 스크립트를 찾음(RELEASE 체크리스트 "Release Strip 켜짐 확인"). `project.binary` 에디터 플러그인 목록·`global_script_class_cache.cfg`에 애드온 경로 글자는 남음(파일 아님, 실행에 안 쓰임).
