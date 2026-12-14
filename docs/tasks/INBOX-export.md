# INBOX 2026-12-14. 실행 파일 내보내기 설정 + 출시 체크리스트 빌드 단계

> 원본 요구 = `docs/feedback/INBOX.md` 2026-12-14 "실행 파일 내보내기 설정". 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** ① Windows Desktop 내보내기 프리셋(`Gravita.exe` + `Gravita.pck`, 제품 이름·버전·아이콘) ② 내보낸 결과로 스모크(메뉴 → 클리어 → 저장 → 언어 → 소리) ③ `docs/RELEASE.md` 4절에 빌드 단계.
- **변경할 파일:**
  - `export_presets.cfg` — 프리셋 0 "Windows Desktop", `export_path = build/windows/Gravita.exe`, `embed_pck = false`(exe + pck 둘), 64비트, 아이콘 = 프로젝트 아이콘.
    - 빼기(exclude_filter): `scenes/tests/*`, `tools/*`, `_tmp/*`, `build/*`, `exports/*`, `addons/godot_ai/{clients,debugger,handlers,testing}/*`, `addons/loop_sync/*`. godot_ai `runtime`·`utils`는 남김(아래 결과). `docs/`·`loop/`·`logs/`·`tools/fonts/src/`는 `.gdignore`라 원래 안 들어감. `.md`·`.py`는 자원이 아니라 넣기에 없으면 안 들어감.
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
- 스크린샷: `docs/screenshots/INBOX-export-pck.png`(pck로 실행한 선택 화면, zh_CN — 한글·한자 정상, 네모 0). 메뉴(en)·ko·ja·ru도 찍어 봄(보관 안 함). 메뉴가 en에서도 한국어인 것은 TL(언어 전환) 범위.
- 템플릿: 루프가 받아 설치 vs **사람 할 일** → 약 1GB + 사용자 폴더 설치 + INBOX가 "못 하면 사람 할 일"이라 함.
- 확인 방법: 템플릿 없으니 생략 vs **pck만 내보내 같은 버전 엔진으로 `--main-pack`** → 들어간 파일·흐름·저장 경로를 실제 내보낸 내용으로 확인(exe 껍데기만 남음).
- 헤드리스 내보내기 자리: 저장소 그대로(③-15 위반, MCP 위험) vs **저장소 밖 복사본 + 에디터 플러그인 끔** → 에디터·MCP 무사.
- 버전: project.godot `config/version` vs **프리셋 file/product_version** → 에디터에서 사람 게임이 돌고 있어 settings_set이 막힘, 프리셋만으로 exe 버전 정보가 됨.
- Linux 빌드: **추천(스팀덱 네이티브, 같은 필터로 프리셋 하나)**, macOS는 공증 비용으로 선택 안 함 → RELEASE 4절.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** `export_presets.cfg`(Windows Desktop, embed_pck 끔, x86_64, 회사·제품 이름, 버전 0.9.0.0, 아이콘 = 프로젝트 아이콘) · `.gitignore` `build/` · checks C18 · RELEASE 4절 빌드 단계 · ARCHITECTURE 내보내기 줄 · RULES 한 줄.
- **처음 발견:** godot_ai `utils/`를 빼자 pck에서 `runtime/game_logger.gd`가 `McpLogBacktrace` 없음으로 파스 에러 → `utils` 남김(C18이 지킴).
- **수치:** 복사 4초(230MB) · `--export-pack` 12초 · pck 41.6MB · 파일 1030개(번역 13·ogg 38·글꼴 6·OFL 2·CREDITS) · 테스트·도구·loop_sync 0.
- **스모크(pck + `Godot_v4.7.2-stable_win64_console.exe --main-pack`):** FlowRunner `DONE ok=true`(메뉴 → Stage 1 클리어 → 저장 → … ) · `user://` = `%APPDATA%/Godot/app_userdata/Gravita`(에디터와 같음, 재실행에 `stage1_cleared=true`) · 13언어 로드·ko/ja/zh_CN/ru 바꿔 찍기 · 음악 재생 1 · 에러 0. 사람 저장 파일은 백업 → 복원.
- **DoD:** 검사 ✓ · 실행 ✓(pck) · 스크린샷 ✓ · 리플레이 - · 회귀 -(게임 코드 안 바꿈)
- **알려진 한계:** exe 자체(템플릿·아이콘·버전 리소스)는 템플릿 설치 뒤 처음 확인 — 🧑 사람 할 일.
