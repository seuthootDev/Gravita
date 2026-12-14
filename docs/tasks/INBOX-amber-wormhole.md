# INBOX 2026-12-14 17:40 — Stage 70·75 Amber 웜홀 끝점 그림 + 검사

> 원본 요구: `docs/feedback/INBOX.md` 17:40 줄. 이 문서는 어떻게 했는가를 적는다.

## 설계 (구현 전에 작성)
- **목표:** `pair_style = 1`(Amber 점선) 쌍의 끝점 그림을 `wormhole_amber.svg`로 맞춘다(70 `FinIn`·`FinOut`, 75 `FinIn2`·`FinOut2`). 그림만 바꾸고 동작은 그대로. 재발 방지 검사를 넣는다.
- **변경할 파일:**
  - `scenes/stages/stage70/Stage70.tscn`, `stage75/Stage75.tscn` — ext_resource `4a` + 끝점 `Sprite2D` texture 덮어쓰기(Stage 10 `AmberIn` 방식 그대로)
  - `tools/wormhole_style.py` + `loop/checks.sh` C19 — 링크 `pair_style`과 끝점 그림이 맞는지(Amber ↔ amber 그림, Blue ↔ 기본 그림)
- **접근 방법:** 씬 파일 직접 수정(두 줄 블록 추가) → loop_sync 재불러오기 → `scene_open`으로 확인. 1~93 전부 검사로 확인.
- **검증 방법:** checks C19 통과, 70·75 실행 스크린샷에서 피날레 Amber 쌍 홀이 주황, 리플레이 70·75 WIN(그림만이라 영향 없어야 함).

## 구현 결과 (마감 시 작성)
- **만든 것·바꾼 것:** 위 설계 그대로. 1~93 검사 결과 걸린 칸 = 70·75 넷뿐(10·60·85·89는 이미 맞음, Blue 링크에 amber 그림인 칸 없음).
- **스크린샷:** `docs/screenshots/INBOX-amber-wormhole-70.png`, `INBOX-amber-wormhole-75.png`
- **DoD:** 검사 ✓ · 실행 ✓ · 스크린샷 ✓ · 리플레이 ✓(70·75) · 회귀 - (그림만)
- **알려진 한계:** 없음.
