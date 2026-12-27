# TC. 엔딩 크레딧 🔍

> PLAN "TC. 엔딩 크레딧" 절이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내.

## 나눔 (한 바퀴에 하나)
- **TCa — 크레딧 뼈대:** 150 Goal 흰 번짐 → 크레딧 씬 → 메뉴. 줌인·추진 불꽃·시 스크롤(13언어)·카드 (가)·지구·"And now, home."·빨리 넘기기/건너뛰기(저장)·크레딧 곡 자리. 옛 `ui/Ending`을 대신함.
- **TCb — 회상 비행:** 길 옆으로 1~150 기믹을 처음 나온 순서대로(실제 씬·제 동작, 뒤 레이어, 이름표 없음). 장 글이 가운데를 지날 때 그 장 기믹 구간이 지나가게 맞춤.
- **TCc — 카드 (나)·메뉴 크레딧/라이선스 화면·FlowRunner "150 클리어 → 크레딧 → 메뉴"·스크린샷 넷·마감** → `loop/STOP`.

## 설계 (구현 전에 작성)
- **흰 번짐과 줌인의 이음(판단):** PLAN TC(12-14)는 "암전 없이 한 컷 줌인", 150 설계(12-25, 더 새 결정)는 "Goal에서 다 하얘진 뒤 크레딧". 둘을 합쳐 **흰 화면이 이음매**: 150 WIN → 흰 번짐 1 → 0.8초 뒤 크레딧 씬(첫 화면 = 흰색 α 1) → 흰색이 1.2초에 걸쳐 걷히는 동안 카메라가 1.8초 ease in-out 줌인(1 → 2.4배). 검은 암전은 없다.
- **150 클리어 흐름:** `HUD`가 마지막 칸 클리어면 패널을 띄우지 않고 0.8초 뒤 `GameState.goto_credits()`(기록은 `win()`이 이미 저장). `GameState.ENDING_SCENE`·`goto_ending` → `CREDITS_SCENE`·`goto_credits`, `ui/Ending.*`은 지움.
- **씬 `scenes/ui/Credits.tscn` + `Credits.gd`(Node2D):** 모든 움직임은 자체 프레임 시계 `_f`(`_physics_process`에서 +1, 빨리 감기면 +4) — 실제 시간 미사용(스크린샷·FlowRunner 재현).
  - 바탕: `starfield_bg` 재질 CanvasLayer(−10) + 별 점 3겹 패럴랙스(코드 `_draw`, 결정적 난수).
  - 세계: 우주선 `ship.svg` + `flame.svg`(늘 켬, 프레임 깜빡임, 연료 없음), +X로 일정 속도. Camera2D가 우주선을 따라가며 우주선을 화면 가운데보다 왼쪽(뒤쪽)에 둔다. 추진 반복음은 끔(음악만).
  - 글: CanvasLayer(맨 앞) 한 열 VBox, 시 줄(`CREDITS_LINE_01..`) + 연 사이 빈 줄, 아래→위 일정 속도 스크롤. 장 제목은 안 냄. 장 시작 줄 번호를 표(`CHAPTER_FIRST`)로 두어 TCb가 기믹 구간을 맞춘다.
  - 카드 (가): 마지막 줄이 위로 사라지는 프레임에 가운데 페이드 인(1초) → 12초 멈춤. "GRAVITA"(크게) / Made by seuthootDev / 빈 줄 / Music — Abstraction / Tallbeard Studios · Ruskerdax / The Cynic Project / cynicmusic.com / pixelsphere.org / Sound — Kenney · rubberduck / Engine — Godot Engine. 번역 = `CREDITS_MUSIC`·`CREDITS_SOUND`·`CREDITS_ENGINE` 낱말뿐.
  - 끝: 카드 끝에 카메라가 2.4 → 1.3배로 물러나며 지구가 오른쪽에서 들어옴 → 카드 페이드 아웃 → `CREDITS_HOME_01`/`02`("And now," / "home.") 페이드 인 → 우주선이 지구 쪽으로 작아지며 들어감 → 흰 빛 → `credits_seen` 저장 → `GameState.goto_menu()`.
  - 조작: Space/Enter 누르는 동안 4배 빨리. Esc = 한 번 본 뒤(`credits_seen`)에만 바로 메뉴. 오른쪽 아래 작은 안내(`CREDITS_HINT_FAST`/`CREDITS_HINT_SKIP`).
  - 길이 목표: 약 2분 20초(줌인 2 + 시 스크롤 ~105 + 카드 13 + 지구 ~18).
- **지구:** `assets/svg/planets/earth.svg` 손으로 쓴 SVG(바다 + 추상 대륙 + 구름 + 반투명 원 대기, 필터 없음) → ASSETS "사람 선택 대기(나중에)".
- **음악:** `Audio.MUSIC["credits"]` = 메뉴 곡(임시), 크레딧 씬이면 그 키 → ASSETS 대기 한 줄(파일만 바꾸면 됨).
- **스킨:** `Credits.ship_texture` 한 곳(TS가 연결).
- **번역:** `strings.csv`에 `CREDITS_*` 13언어(en = 초안 영어판 원문 그대로, ko = 한국어판, 나머지 루프 번역) → `tools/fonts/subset.py` → C15·C16·C17.
- **검증:** checks PASS · `Credits.tscn` 단독 실행 스크린샷(흰 걷힘·줌인 직후·시 중간·카드·지구) · 150 해법 재생 → Goal → 크레딧 진입(창 모드 `_tmp/rv150.tscn` 또는 FlowRunner) · 로그 에러 0.

### TCb 설계 — 회상 비행
- **새 파일 `scenes/ui/CreditParade.gd`(Node2D, `Credits._parade`에 붙음):** 표 `LIST` = `[프리팹, 지나가는 프레임 키, 위/아래, 배율, export 덮어쓰기, 딸림(위성·포대 대상)]` 한 줄씩, 처음 나온 순서(GIMMICKS 1·3절 · 초강화판 절). 기믹이 늘면 표에 한 줄.
- **지나가는 프레임:** 줄마다 프레임을 적지 않고 **기준점** 사이를 같은 간격으로 채움(최종 값은 리뷰 줄 참고). 세계 x = 그 프레임의 카메라 가운데 x(`1.5·f + 115`).
- **배치:** y = ±92 번갈아(줌 2.4에 보이는 세계 높이 ±135), 기본 배율 0.35(태양·거성 0.25, 블랙홀류 0.3), `_parade.modulate` 어둡게(0.72). 글은 맨 앞 CanvasLayer 그대로.
- **움직임:** 스테이지가 없으므로 Credits가 매 프레임 `_parade.tick(_f)` → 화면 근처(카메라 ±450 세계 px) 항목만 보이고 그 안의 `sim_mover`에 `sim_tick(_f/60)`(③-6 자체 프레임 시계). 먼 항목은 `visible=false`·tick 안 함. 기믹 스크립트는 `stage` 그룹이 없으면 null로 넘어감(PlanetGravity·Turret·CryoFrost 등 확인) — 우주선은 물리체가 아니라 충돌 없음.
- **빼는 것:** 스테이지 상태에 묶여 혼자 못 서는 것(테서랙트 방·피날레 구간·별·구조 해법 등)은 몸체 그림만 되는 프리팹으로 대신하거나 뺌 — 실행해서 로그 에러 나는 줄은 표에서 빼고 결과에 적음.
- **검증:** checks PASS · `_tmp/cr_jump.tscn`로 장 가운데 프레임 스크린샷(980·2036·3306·4257·5100·6800) · 에디터 실행 로그 에러 0 · FlowRunner 150 → 크레딧 → 메뉴 그대로.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: ![](../screenshots/TCa-credits.png) (줌인 직후 f100 · 1장 f1000 · 카드 f6700 · 지구 f7720, 도구 `_tmp/cr_jump.tscn` = `jump_to` 지점마다 PNG 저장)
- 시 열 위치: 가운데 열(우주선 x 0.38) → 첫 실행에서 글 줄이 우주선 위를 지나 겹침 → **시 열 가운데 0.62·폭 ≤ 720, 우주선 0.26** → 글이 우주선을 안 덮고, 우주선 앞(오른쪽)이 글·기믹 자리로 트임. "조금 뒤쪽"(PLAN)보다 더 뒤지만 겹침이 없는 쪽을 고름.
- 카드 위치: 시 열과 같이 오른쪽 vs **화면 가운데(PLAN 그대로)** → 가장 긴 줄(The Cynic Project …)이 우주선 코에서 약 10px 떨어져 안 겹침, 가운데 유지.
- 흰 이음: Goal 흰 번짐 → 크레딧 첫 화면 흰색 → 걷히며 줌인(f40 회색 반투명 화면에서 우주선이 커지는 것 확인). 암전 없음.
- 지구 자전: 처음 `0.0006·_f`라 f8000에서 구름이 세로로 서 보임 → 물러나기 시작부터 `0.0004·(f − end_f)`(거의 정면 그대로).

- **TCb 회상 비행:** ![](../screenshots/TCb-parade.png) (f3600 — 3장 "낯선 이들" 글 + 포대·급유선, 18지점 f300~7050을 `_tmp/cr_jump.tscn`로 찍어 봄)
  - 배율 0.6·y ±100(첫 안) → 행성이 화면 위아래에서 잘리고 영향권 링이 글을 다 덮음 → **0.35·y ±92**.
  - 기준점 첫 안(블랙홀 900·펄서 1750·포대 3150·방 4150·이중 5150)은 펄서~렌즈 18개가 78f 간격으로 몰려 f2200에 다섯이 겹침 → **260·750·1050·2900·3650·5700·7050**(간격 61~135f, 화면에 3~4개). 장 글과: 1장(f980) 블랙홀·웜홀, 3장(f3306) 포대·급유선, 4장(f4257) 주황 블랙홀 → 강화판, 이중 테서랙트·초강화판은 시 끝 → 카드 동안(PLAN "카드 동안 강화판·후반").
  - 설치탄은 자식 `Payload`가 있어야 함(경고) → 표에 본체 자식 딸림(`in`)으로 지자기 폭풍·플라즈마 폭풍. 중력건 대상은 본체 옆 `../Main` 경로를 `_ready` 전에.
  - 글 위를 지나는 밝은 기믹(태양·요정 부채꼴)은 0.72로 어둡게 + 글 외곽선으로 읽힘. 카드 동안 강착류 띠·검은 요정이 카드 위아래로 지나감 — 카드 글과 안 겹침.

## 구현 결과 (마감 시 작성)
- **TCa 만든 것(2026-12-28):** `scenes/ui/Credits.gd/.tscn` · `GameState.goto_credits`(옛 `ui/Ending`·`goto_ending` 지움) · `HUD._on_cleared` 마지막 칸 = 패널 없이 0.8초 뒤 크레딧(현재 씬일 때만) · `Audio.MUSIC["credits"]`(메뉴 곡 임시) · `assets/svg/planets/earth.svg` · `strings.csv` `CREDITS_LINE_01..29`·`HOME_01/02`·`MUSIC`·`SOUND`·`ENGINE`·`HINT_FAST`·`HINT_SKIP` 13언어(en = 초안 영어판 그대로, ko = 한국어판) · 글꼴 서브셋 다시 · FlowRunner 마지막 칸 = "clear → credits (no panel)"·"credits → menu"·"credits seen saved".
- **수치:** 흰 걷힘 72f · 줌인 108f(1 → 2.4) · 우주선 1.5px/f · 시 스크롤 150f부터 6300f · 카드 등장 f6451(1152×648) + 페이드 60 + 12초 · 물러남 180f(→ 1.3) · 접근 420f · 흰 빛 90f → 메뉴 ≈ f7980(2분 13초). 장 첫 줄이 가운데 오는 프레임 = 980·2036·3306·4257·5100(TCb 기믹 구간 기준).
- **확인:** checks PASS · FlowRunner 창 모드 `DONE ok=true`(150 WIN → Credits → StartScreen) · 에디터 실행 게임 로그 에러 0.
- **TCb 만든 것(2026-12-28):** `scenes/ui/CreditParade.gd`(표 `LIST` 74줄 = 행성 6·위성·인공위성 → 소행성·잔해 → 블랙홀·웜홀 둘 → 단원 2~11 → 포대·급유선·중력건·구조 캡슐·설치탄 → 주황 블랙홀 → 강화판 A~I(강화 테서랙트는 주황 블랙홀로 대신) → 이중(주황 둘) → 초강화판 9 → 붕괴 블랙홀) · `Credits`가 `build`·매 프레임 `tick(_f, cam_x)` · `PARADE_TINT`. 기믹 스크립트 고침 없음. 빠진 것: 테서랙트 방 안·피날레 구간·별(스테이지 상태에 묶임).
- **확인(TCb):** 게임 로그 경고·에러 0(18지점 스크린샷 실행) · checks PASS · FlowRunner 창 모드 `DONE ok=true`(150 WIN → 크레딧(회상 포함) → 메뉴).
- **남은 것:** TCc 카드 (나)·메뉴 크레딧/라이선스 화면·스크린샷 넷·마감·`loop/STOP`. 개발 PC 진행도에 `credits_seen`이 켜짐(첫 실행 시험 때) — Esc 안내가 바로 보임, 문제 없음.
