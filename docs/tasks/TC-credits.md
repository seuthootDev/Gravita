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

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- (TCa 실행 뒤 채움)

## 구현 결과 (마감 시 작성)
- (TCa 진행 중)
