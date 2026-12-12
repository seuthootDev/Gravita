# T126b. 테서랙트 시뮬 (sim32 + 엔진 일치 + 틀린 포인트 격자 도구)

> PLAN.md T126b + 스펙 `docs/superpowers/specs/2026-12-13-stage81-90-ideas.md` 2절(시뮬 줄)이 원본 요구사항이다. 엔진 = `docs/tasks/T126a-tesseract-engine.md`. 150줄 이내.

## 설계 (구현 전에 작성)
- **목표:** 81~90 탐색용 파이썬 시뮬. ① 방 없는 배치는 sim31과 비트까지 같음(`t126.py eq`) ② 테스트 씬 `T126a_Tess` OBJ 7줄과 결과·프레임·포인트 일치(`t126.py obj`) ③ 틀린 포인트 격자 도구(`t126.py wrong`)로 테스트 씬 틀린 포인트 둘 WIN 0.
- **sim32 = sim31 + `lay['tess']`** = dict(`hole`=[(x,y)…] 주황 블랙홀, `room`=dict(`p` 방 원점(전역), `size`, `entry` 로컬 자리, `vel`), `points`=[(x,y)…] 전역 포인트 자리(번호 = 목록 순서)). 없으면 커널이 한 줄도 다르게 돌지 않는다(`has_tess` False 분기).
  - **한 run = 본 맵 1 + 방**(스펙 "본 맵 1·방은 한 run"). 본 맵 2는 sim32를 `tess` 없이(= sim31 그대로) + 고른 포인트의 오렌지 요소를 원본 기믹 항목으로 넣어 돈다.
  - **주황 블랙홀:** 중력 = BH 등급 그대로(BB 행, 종류 12), 몸체 검사 없음(KillZone 없음 → 검사 목록에서 뺌). 코어 = 우주선 중심 거리 < `24*HB` = 20.4.
  - **판정 자리(엔진 `_tess_step`):** 멈추지 않은 프레임의 적분·피날레 진입·접촉(반사판·길 입구·정거장) **뒤, 능력 앞**. 넘어간 프레임은 능력·열·구름·검사·별·웜홀·최고 속력을 건너뛴다(엔진: 그 프레임 return).
  - **MAIN1 → ROOM:** 자리 = `room.p + entry`, 속도 = `vel`, 회전 = 속도 각, 길에서 내림, FRB 이전 자리 = 진입 자리, 맵 밖 사각형 = 방 사각형(+ 같은 margin). frame·입력·연료 이어짐. 출력 `core_f` = 그 frame(엔진 frame과 같음).
  - **ROOM → 포인트:** 우주선 중심 거리 < `TESS_POINT_R 26 + REACH 18` = 44 → 결과 16 `POINT`, 출력 `pt` = 번호, `pt_f` = 그 frame. 방 안 실패(몸체·맵 밖)는 평소 코드.
  - `lay['tess']`가 있으면 Goal·별은 끔(엔진: Goal·별은 MAIN2에서만). `room`이 없으면 코어에서 결과 17 `CORE`로 끝(탐색에서 본 맵 1만 잴 때).
- **`t126.py`:** `eq [seed 수]`(t118b eq와 같은 틀: t106 cases + kitchen + T110a·T110b·T118a·T118b 표를 sim31 vs sim32) · `obj`(테스트 씬 배치 `MAIN1`·`main2(k)`로 OBJ 7줄 표, 엔진 기대값과 나란히 + 일치 여부) · `wrong [이름]`(격자).
- **틀린 포인트 격자 `wrong_grid(lay2, Ls, As, Ns, items)`:** 본 맵 2 배치(틀린 포인트 요소를 넣은 것)에서 L(한 주기, 주기 기믹이 없으면 출발 창 범위) × A × N(한 번 밀기, 연료 안) × 아이템 설정(없음 + 저장 아이템 지름길 설정 목록)마다 WIN 수. 틀린 포인트는 0이어야, 맞는 포인트는 > 0(도구 자체 확인). 스테이지 태스크(T127~)가 그 스테이지 배치 함수를 넘겨 그대로 쓴다.
- **변경할 파일:** `tools/stage_sim/sim32.py`(새) · `tools/stage_sim/t126.py`(새) · `docs/ARCHITECTURE.md` 시뮬 줄 · PROGRESS. 게임 코드 변경 없음.
- **검증:** checks PASS · `t126.py eq` fails 0 · `t126.py obj` 7줄 일치 · `t126.py wrong` P1·P2 WIN 0(P0 > 0). 게임 화면 변경 없음 → 실행은 T126a 테스트 씬 리플레이(OBJ) 그대로 확인.

## 리뷰와 추천
- 그림: [sim32 본 맵 1·방 궤적](../screenshots/T126b-sim32-room.png) — 세 입력 모두 코어 frame 254 → 방 진입 (120,324), 밀기 길이에 따라 P0·P1·P2(엔진과 같은 포인트).
- **검토한 대안 → 추천안 → 이유:**
  - 코어에서 끝(결과 하나) vs **방까지 한 run** → 한 run(+ `room` 없으면 17 CORE). 스테이지 탐색은 "본 맵 1 입력 → 어느 포인트" 표가 한 번에 나와야 하고, 방은 먼 좌표라 같은 커널로 충분.
  - 결과 코드: 스펙의 15 `TESS`는 이미 `LASER`(sim28) → **16 `POINT`·17 `CORE`**로 새 번호.
  - 넘어간 프레임 처리: 능력 묶음을 `if not tj:`로 감싸고 뒤에서 `continue` → 엔진 `_tess_step` return과 같은 순서(검사·별·웜홀·최고 속력 건너뜀). 방 없는 배치는 `tj`가 늘 False라 sim31과 비트까지 같음.

## 구현 결과 (마감 시 작성)
- **만든 것:** `tools/stage_sim/sim32.py`(sim31 복사 + 머리말·`lay['tess']` 해석·커널 `tph` 층·`TROOM`·출력 `core_f`/`pt`/`pt_f`, 맵 밖 사각형을 지역 변수로), `tools/stage_sim/t126.py`(`eq`·`obj`·`wrong`, 테스트 씬 배치 `MAIN1`·`main2(k)`·`wrong_grid`·`item_sets`). 게임 코드 변경 없음.
- **eq:** seed 0·7 × kitchen 40 = 130 cases, 각 36,493 runs fails 0(T110a·T110b·T118a·T118b 표 포함).
- **obj (엔진 OBJ 7줄 + 코어):** core_only CORE 254 · answer WIN 179 pt 0 · short_p1 MAP_OUT 313 pt 1 · mid_p2 MAP_OUT 350 pt 2 · force_p0/p1/p2 같은 값 · room_idle TIMEOUT 7200 — **ALL OK**. 방 포인트 frame(sim) = P0 432 · P1 561 · P2 429(엔진 OBJ에는 안 찍힘).
- **wrong 격자:** L 0~57(3) × A 0~237(3) × N 2~119(3) = 20×80×40 × 아이템(없음·fuel_boost·shield·본 맵 2 행성 중력 셋) → P1·P2 WIN 0, P0(답) 64,020/64,020(테스트 배치라 거의 다 WIN). 약 5초.
- **배운 것:** `Planet_Ice` 프리팹은 얼음 **그림**뿐(능력 없음 — 능력 얼음은 따로). 처음 `ab='ice'`로 옮겨 방 두 줄이 어긋났다 → 씬 옮길 때 프리팹 스크립트를 확인.
- **DoD:** 검사 ✓ · 실행 ✓(T126a 테스트 씬 실행, 게임 로그 에러 0) · 스크린샷 ✓(시뮬 궤적 그림) · 리플레이 -(게임 코드 변경 없음, 엔진 일치 = obj) · 회귀 ✓(eq)
