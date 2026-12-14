# INBOX 2026-12-14. 실행 파일 내보내기 설정 + 출시 체크리스트 빌드 단계

> 원본 요구 = `docs/feedback/INBOX.md` 2026-12-14 "실행 파일 내보내기 설정". 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** ① Windows Desktop 내보내기 프리셋(`Gravita.exe` + `Gravita.pck`, 제품 이름·버전·아이콘) ② 내보낸 결과로 스모크(메뉴 → 클리어 → 저장 → 언어 → 소리) ③ `docs/RELEASE.md` 4절에 빌드 단계.
- **변경할 파일:**
  - `export_presets.cfg` — 프리셋 0 "Windows Desktop", `export_path = build/windows/Gravita.exe`, `embed_pck = false`(exe + pck 둘), 64비트, 아이콘 = 프로젝트 아이콘, 버전 = `application/config/version`.
    - 빼기(exclude_filter): `scenes/tests/*`, `tools/*`, `_tmp/*`, `build/*`, `exports/*`, `addons/godot_ai/*`(단 `addons/godot_ai/runtime/*`는 넣기 — 자동 로드 `_mcp_game_helper`가 씀, 내보낸 빌드에선 디버거가 없어 가만히 있음), `addons/loop_sync/*`, `*.md`, `*.py`. `docs/`·`loop/`·`logs/`·`tools/fonts/src/`는 `.gdignore`라 원래 안 들어감.
    - 넣기(include_filter): `assets/i18n/*.translation`(CSV 가져오기 결과, 자원 참조가 아니라 프로젝트 설정으로만 불림) · `assets/fonts/OFL*.txt`(크레딧 화면이 읽음).
  - 버전 = 프리셋 `application/file_version`·`product_version` "0.9.0.0"(project.godot은 에디터가 실행 중이라 안 건드림. 출시 때 1.0.0.0, 체크리스트에 적음).
  - `.gitignore` — `build/`.
  - `docs/RELEASE.md` 4절 — 빌드 단계(INBOX ③ 항목 그대로, 사람 할 일 표시, Linux = 추천안).
  - `loop/checks.sh` — 프리셋이 있고 빼기·넣기 필터 핵심이 남았는지(C18).
- **접근 방법:**
  - 내보내기 템플릿(`%APPDATA%/Godot/export_templates/4.7.2.stable/`)이 **없다**. 템플릿은 약 1GB 다운로드 + 사용자 폴더 설치라 루프가 하지 않고 **사람 할 일**로 적는다(INBOX 지시: BLOCKED 대신 넘어감).
  - 템플릿 없이 할 수 있는 확인 = **pck만 내보내기**(`--export-pack`)를 쓰고 그 pck를 같은 버전 엔진 실행 파일로 `--main-pack` 실행. 들어간 파일(번역·글꼴·소리)·`user://` 경로·흐름을 실제 내보낸 내용으로 본다.
  - ③-15(에디터 켜진 채 헤드리스 에디터 금지, godot_ai 플러그인이 MCP 서버를 건드림) 때문에 **저장소 밖 복사본**(`%TEMP%/gravita_export/`, `.godot` 캐시 포함, `editor_plugins`에서 `godot_ai`·`loop_sync` 뺌)에서 헤드리스 내보내기를 돈다.
- **검증 방법:** pck 목록에 번역 13개·글꼴·ogg가 있고 `scenes/tests`·`tools`가 없음. `--main-pack`으로 실행해 메뉴 → Stage 1 클리어 → 저장 파일 → 언어 바꿈 → 스크린샷. checks 통과.

## 리뷰와 추천
- (구현 뒤)

## 구현 결과 (마감 시 작성)
- (구현 뒤)
