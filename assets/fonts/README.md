# 글꼴 (SIL Open Font License 1.1)

| 파일 | 원본 | 저작권 | 라이선스 |
|---|---|---|---|
| `noto_sans.ttf` | Noto Sans (가변 wdth·wght) | Copyright 2022 The Noto Project Authors | `OFL.txt` |
| `noto_sans_mono.ttf` | Noto Sans Mono (가변 wdth·wght) | Copyright 2022 The Noto Project Authors | `OFL.txt` |
| `noto_sans_kr.ttf` · `_jp` · `_sc` · `_tc` | Noto Sans KR·JP·SC·TC (가변 wght) | Copyright 2014-2021 Adobe, with Reserved Font Name 'Source' | `OFL-CJK.txt` |

- 원본 주소: `https://github.com/google/fonts/tree/main/ofl/<notosans|notosansmono|notosanskr|notosansjp|notosanssc|notosanstc>`
- 여기 파일은 **서브셋**(OFL "Modified Version") — 게임이 쓰는 글자만 남김. 글꼴 이름은 원본 그대로(예약 이름 'Source'를 쓰지 않음).
- 다시 만들기: 원본 `.ttf`를 `tools/fonts/src/`에 받고(`NotoSans.ttf`처럼 축 표기 뺀 이름) `python tools/fonts/subset.py`. 검사 = `--check`(`loop/checks.sh` C17).
- 사슬: `gravita_sans.tres`(기준 Noto Sans + 한중일 fallbacks, 시스템 대체 끔) — 순서는 `UiKit.apply_locale_fonts()`가 언어마다 바꾼다.

## UI·엔딩 크레딧 손글씨 (2026-12-28)

원본은 모두 `https://github.com/google/fonts/tree/main/ofl/`에서 받아 `tools/fonts/src/`에 둔다(커밋 안 함). 라이선스 = `OFL-Hand.txt`.

| 출력 | 원본(폴더) | 언어 |
|---|---|---|
| `hand_ko.ttf` | NanumPenScript.ttf (nanumpenscript) | 한국어 |
| `hand_latin.ttf` | Caveat.ttf (caveat, `Caveat[wght].ttf`) | 영·스·프·독·포·러·폴·튀·이 |
| `hand_ja.ttf` | Yomogi.ttf (yomogi) | 일본어 |
| `hand_sc.ttf` | LongCang.ttf (longcang) | 중국어 간체 |
| `hand_tc.ttf` | LXGWWenKaiTC.ttf (lxgwwenkaitc) | 중국어 번체 |
