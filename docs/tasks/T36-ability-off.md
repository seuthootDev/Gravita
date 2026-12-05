# T36. 능력 무효 아이템 🔍

> PLAN.md의 해당 섹션이 원본 요구사항이다. 이 문서는 **어떻게 했는가**를 기록한다. 150줄 이내로 쓴다.

## 설계 (구현 전에 작성)
- **목표:** `ITEMS`에 `ability_off`(능력 행성에만 걸림, 그 판 동안 능력·특수 효과 끔, 중력 그대로) + `UNIT_REWARDS.stage20 = {ability_off: 3}`. 아이템 테스트 리플레이(얼음·화염 각 1), FlowRunner에 Stage 20 보상·걸기, 스크린샷 자체 리뷰.
- **변경할 파일:**
  - `scenes/core/GameState.gd` — `ITEMS.ability_off`(`mult` 1.0, `target: "ability"`, 이름 "능력 무효"·short "무효"·desc "능력만 끔"), `UNIT_REWARDS.stage20`, `item_fits(item, node)`(대상 규칙 한 곳).
  - `scenes/stages/StageBase.gd` — `arm_item`이 `item_fits`로 대상 확인, `_rebuild_item_mult`가 능력 행성의 `ability_on`을 다시 맞춘다(아이템이 껐던 것만 다시 켬 → `ability_off` 걸린 것만 끔. ReplayRunner `ability_off` 테스트가 직접 끈 것은 건드리지 않는다).
  - `scenes/ui/HUD.gd` — 대상이 아니면 "능력 무효: 얼음·화염 행성에만 걸 수 있습니다"(지금은 "남은 개수가 없습니다"로 잘못 나옴).
  - `assets/svg/ui/item_ability_off.svg` (48×48, 새 에셋 → 에셋 선택 대기).
  - `scenes/tests/ReplayRunner.gd` — `ITEM_TESTS`에 Stage 20 두 줄. `scenes/tests/FlowRunner.gd` — 보상 3개, Stage 20에서 걸기(일반 아님 거절)·효과·소모.
- **접근 방법:**
  - 배율 경로를 타지 않는다(`mult` 1.0 = 중력 그대로). 효과는 `AbilityPlanet.ability_on`(T30이 이미 판정·특수 효과를 함께 끄게 만들어 둠)을 StageBase가 `items`에서 다시 계산해 정한다 → 걸기·해제·R·리플레이(`stage.items`) 모두 한 길.
  - 대상 규칙: 아이템 표의 `target`(없으면 모든 중력원, `"ability"`면 `is_ice`가 있는 노드). 스테이지·HUD 둘 다 `GameState.item_fits`만 본다.
  - 열 게이지는 그대로 둔다(화염에 걸면 0%에 머물러 "열이 안 쌓인다"가 보인다).
  - 색: 라임 `#B8F04A` — 강화 주황·약화 하늘·제거 회색·역중력 분홍·Goal 민트·위험 빨강·등급 링과 겹치지 않음.
  - 5종 바: 압축 버튼 5개가 바 자리(x≈688~1128)에 들어가는지 스크린샷으로 본다. 넘치면 버튼 여백을 줄인다.
- **아이템 테스트(시뮬 `sim12`, Stage 20, L30):** 얼음 무효 = 기본 해법 `[39,87]` WIN → MAP_OUT(258). 화염 무효 = 늦게 밀기 `[178,224]` HEAT(시뮬 207, 엔진 206) → WIN(시뮬 332) — 무효가 길을 여는 예(이웃 A 177~180도 같음).
- **검증 방법:** checks, 헤드리스 ReplayRunner(1~20 WIN + `items_effect=true`), 에디터 FlowRunner `ok=true`, 로그 에러 0, 스크린샷(5종 바 + 얼음·화염에 건 상태)을 직접 리뷰.

## 리뷰와 추천 (스크린샷 기반 자체 리뷰)
- 스크린샷: `docs/screenshots/T36-ability-off.png`(Stage 20 준비 단계, 아이템 5종, IcePlanet에 능력 무효 + 능력 무효 선택·커서는 화염 행성). 얼음 행성은 서리 원판·결정이 사라지고 라임 링 + 아이콘, 화염 행성은 열기 효과 그대로 → 무엇이 꺼졌는지 한눈에 읽힌다. 테두리·겹침·글자 잘림 없음.
- 5종 바 폭: 제목 "아이템" + 버튼 5개(바 왼쪽 x≈630, 첫 스크린샷) / 버튼 여백 줄이기(글자 형식 `키  ×개수`가 FlowRunner 검사와 묶여 있고 줄여도 ≈460) / **5종이면 제목을 숨김** → 바 왼쪽이 4종 때 자리(x≈688)로 돌아온다. x≈630이면 Stage 9 별(630, 468)에 바 모서리가 닿는다(전 스테이지 좌표를 훑어 찾음). 이름은 안내 줄이 말하므로 제목이 없어도 뜻이 통한다.
- 고른 뒤 안내 줄이 가장 긴 줄이라 바를 다시 x≈645까지 넓혔다 → desc를 "얼음·화염 능력 끔" → **"능력만 끔"**(중력은 그대로라는 뜻도 담김). 대상이 아닌 천체를 누르면 "능력 무효: 얼음·화염 행성에만 걸 수 있습니다".
- 걸린 행성 표시: 능력 효과를 흐리게 / **아예 끔**(T30 `ability_on=false`가 판정과 효과를 함께 끔) → 판정과 화면이 어긋나지 않는다. 중력 링(GravityViz)은 그대로 둬서 "당김은 남는다"가 보인다.
- 열 게이지: 화염을 무효로 해도 게이지 줄은 남긴다(0%에 머물러 "열이 안 쌓인다"가 보임).
- 색: 라임 `#B8F04A` → 다른 4종·Goal 민트·위험 빨강·등급 링과 다르다. 아이콘 = 행성 + 눈송이(왼쪽 위)·불꽃(오른쪽 아래) + 라임 사선. 26px에서도 "행성 + 금지"로 읽힌다.

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 설계대로. `GameState.ITEMS.ability_off`·`item_fits`·`UNIT_REWARDS.stage20`, `StageBase._ability_off_nodes`(아이템이 끈 행성만 다시 켬), HUD 거절 문구·5종이면 바 제목 숨김, 아이콘 SVG. FlowRunner `_check_items`가 stage15 첫 클리어도 직접 준다 — STAGES 끝이 stage16+가 된 T31부터 unit2(T29) 검사가 `gravity_off == 0`이라 조용히 빠지고 있었다.
- **튜닝 값·수치:** `ability_off` ×1(중력 그대로), 보상 3, 색 `#B8F04A`, desc "능력만 끔". 바 제목은 보이는 아이템 5종 이상이면 숨김.
- **아이템 테스트(헤드리스):** `ITEM stage20 {IcePlanet: ability_off} base=WIN item=FAIL(MAP_OUT) 258/258` · `ITEM stage20 {Planet: ability_off} base=FAIL(HEAT) item=WIN 332/332`(시뮬과 같음). 전체 `DONE all_win=true deterministic=true idle_fails=true all_star=true base_no_star=true items_deterministic=true items_effect=true objects_ok=true`.
- **FlowRunner(에디터):** Stage 10 보통 천체 거절 + 이유 문구 / unit2(4+ 버튼) / unit3: 보상 3·바 끝, 5 압축 버튼·`5 무효`, 키로 IcePlanet 걸기(ability_on false, 배율 1, 화염 그대로) → 화염 클릭(2개) → 얼음 다시 클릭(해제·다시 켜짐) → R 유지 → `[178,224]` WIN·열 0 → 소모 3→2. `[FLOW] DONE ok=true`, FAIL 0줄, 게임 로그 에러 0. 에디터 로그는 BACKLOG [T13c] loop_sync 줄과 옛 `_tmp/T34Shot.gd` 파스 오류(이미 지운 파일, 지난 바퀴 기록)뿐.
- **스크린샷:** `docs/screenshots/T36-ability-off.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(1~20 + 아이템 6개) · 회귀 ✓(FlowRunner ok=true)
- **겪은 것:** FlowRunner 파스 에러(`var k :=` 타입 추론)는 에디터 실행에서 아무 로그 없이 멈춘다 → 헤드리스 25초 실행으로 찾았다. 그 직후 에디터 실행이 import 이벤트 뒤 시작 화면 실행으로 바뀐 적이 있다 → 프로세스 명령줄(`--scene`)로 FlowRunner가 떴는지 확인한다.
- **알려진 한계·BACKLOG로 보낸 것:** Python 시뮬에 아이템 배율은 여전히 없다(T19 BACKLOG). 능력 무효는 `sim12`의 `ability_on=False`(= `strip`)로 같은 효과를 낸다. 아이콘은 에셋 선택 대기.
