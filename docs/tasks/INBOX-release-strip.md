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
  - `project.godot` — `editor_plugins/enabled`에 release_strip 추가(에디터 MCP `settings_set`이 아니라 파일에 한 줄: 에디터가 켜진 채면 다음 에디터 시작 때 켜짐 → 확인은 저장소 밖 복사본 헤드리스 내보내기로).
  - `loop/checks.sh` C18 — 옛 "godot_ai runtime 빼지 마라"를 뒤집음: exclude에 `addons/godot_ai/*`·`addons/loop_sync/*`가 있고, release_strip 플러그인이 켜져 있고 `_mcp_game_helper`를 지우는 줄이 있는지.
  - `docs/RELEASE.md` 4절 한 줄 · `docs/ARCHITECTURE.md` 내보내기 줄 · `docs/RULES.md` C18 줄.
- **접근 방법:** INBOX 추천안(EditorExportPlugin). autoload 경로만 빈 스텁으로 바꾸는 안은 pck에 godot_ai 파일 1개가 남아 ② "0개"를 못 지켜 버림. feature 태그 덮어쓰기(`autoload/x.template`)는 autoload 목록에 적용되는지 불확실해 버림.
- **검증 방법:** INBOX-export와 같은 방식 — 저장소 밖 복사본(`%TEMP%/gravita_strip/`, godot_ai·loop_sync 에디터 플러그인 끔, release_strip 켬)에서 `--headless --export-pack` → pck 파일 목록에 `addons/godot_ai`·`loop_sync`·`release_strip` 0개 · pck의 `project.binary`에 `_mcp_game_helper` 없음 → 엔진 `--main-pack`으로 FlowRunner 스모크 `ok=true`·autoload 오류 0 · 복사본 `project.godot`이 내보내기 뒤에도 autoload를 가짐(되돌림 확인). checks 통과.

## 리뷰와 추천
- (마감 시 작성)

## 구현 결과 (마감 시 작성)
- (마감 시 작성)
