# 조작 여유 폭 전체 표 (자동 생성 — `python tools/robust/robust.py table`, 읽는 법 = docs/stages/robustness.md)

조작별 판정 폭 f(60f = 1초, ⚠ = 6f 미만, `(고정 n)` = 다음 밀기를 다시 맞추지 않은 폭) · 2차원 = 마지막 밀기 (시작×길이) ±6 연결 WIN 칸 수(? = 시간 초과).

| # | 해법 | 층 | 조작별 폭 | 2차원 |
|---|---|---|---|---|
| 1 | base | main | L 9 · A0 ≥17 · N0 ≥17 | 169 |
| 2 | base | main | L 9 · A0 14 · N0 ≥17 | 158 |
| 3 | base | main | L 9 · A0 ≥17 · N0 13 | 169 |
| 4 | base | main | L 9 · A0 ≥17 · N0 ≥17 | 169 |
| 5 | base | main | L 9 · A0 ≥17 · N0 ≥17 | 169 |
| 6 | base | main | L 9 · A0 ≥17 · N0 ≥17 | 169 |
| 7 | base | main | L ≥17 · N0 ≥17 | 13 |
| 8 | base | main | L 9 · N0 6(고정 3) · A1 15 · N1 ≥17 | 160 |
| 9 | base | main | L ≥17 · N0 빈 탱크(고정 15) | 13 |
| 9 | star | main | L ≥17 · N0 빈 탱크(고정 8) | 10 |
| 10 | base | main | L 9 · N0 ≥17 | 13 |
| 11 | base | main | L ≥17 · N0 빈 탱크(고정 8) | 10 |
| 11 | star | main | L ≥17 · N0 빈 탱크(고정 7) | 10 |
| 12 | base | main | L ≥17 · N0 15 | 13 |
| 12 | star | main | L ≥17 · N0 빈 탱크(고정 6) | 9 |
| 13 | base | main | L ≥17 · N0 ≥17 | 13 |
| 13 | star | main | L ≥17 · N0 8 | 8 |
| 14 | base | main | L ≥17 · N0 ≥17 | 13 |
| 14 | star | main | L 10 · N0 10 | 10 |
| 15 | base | main | L ≥17 · N0 8 | 7 |
| 15 | star | main | L ≥17 · N0 7 | 7 |
| 16 | base | main | L ≥17 · N0 ≥17 | 13 |
| 16 | star | main | L ≥17 · N0 6(고정 3) · A1 ≥17 · N1 빈 탱크(고정 13) | 163 |
| 17 | base | main | L ≥17 · A0 ≥17 · N0 빈 탱크(고정 9) | 156 |
| 17 | star | main | L ≥17 · A0 8 · N0 빈 탱크(고정 8) | 99 |
| 18 | base | main | L ≥17 · A0 ≥17 · N0 빈 탱크(고정 9) | 137 |
| 18 | star | main | L ≥17 · A0 11 · N0 빈 탱크(고정 6) | 93 |
| 19 | base | main | L ≥17 · A0 12 · N0 빈 탱크(고정 8) | 91 |
| 19 | star | main | L ≥17 · A0 11 · N0 6 | 50 |
| 20 | base | main | L ≥17 · A0 9 · N0 9 | 47 |
| 20 | star | main | L ≥17 · A0 7 · N0 7 | 32 |
| 21 | base | main | L ≥17 · N0 빈 탱크(고정 15) | 13 |
| 21 | star | main | L ≥17 · N0 10 | 10 |
| 22 | base | main | L ≥17 · A0 ≥17 · N0 ≥17 | 169 |
| 22 | star | main | L ≥17 · A0 13 · N0 9 | 84 |
| 23 | base | main | L ≥17 · A0 ≥17 · N0 14 | 153 |
| 23 | star | main | L ≥17 · A0 ≥17 · N0 8 | 99 |
| 24 | base | main | L ≥17 · A0 ≥17 · N0 빈 탱크(고정 9) | 125 |
| 24 | star | main | L ≥17 · A0 ≥17 · N0 8 | 61 |
| 25 | base | main | L ≥17 · A0 ≥17 · N0 8 | 99 |
| 25 | star | main | L ≥17 · A0 15 · N0 7 | 81 |
| 26 | base | main | L ≥17 · A0 15(고정 7) · N0 빈 탱크(고정 1) · A1 ≥17 · N1 빈 탱크(고정 6) | 80 |
| 26 | star | main | L ≥17 · A0 12(고정 1) · N0 빈 탱크(고정 1) · A1 8 · N1 빈 탱크(고정 2) | 58 |
| 27 | base | main | L ≥17 · A0 10 · N0 ≥17(고정 16) · A1 ≥17 · N1 9 | 95 |
| 27 | star | main | L ≥17 · A0 10(고정 6) · N0 12 · A1 ≥17 · N1 빈 탱크(고정 10) | 169 |
| 28 | base | main | L ≥17 · A0 ≥17 · N0 13(고정 10) · A1 ≥17 · N1 빈 탱크(고정 15) | 169 |
| 28 | star | main | L ≥17 · A0 ≥17 · N0 9(고정 4) · A1 15 · N1 빈 탱크(고정 6) | 149 |
| 29 | base | main | L ≥17 · A0 6(고정 1) · N0 12 · A1 ≥17 · N1 10 | 133 |
| 29 | star | main | L ≥17 · A0 ≥17(고정 12) · N0 ≥17(고정 15) · A1 12 · N1 빈 탱크(고정 9) | 148 |
| 30 | base | main | L ≥17 · A0 ≥17(고정 7) · N0 빈 탱크(고정 5) · A1 ≥17 · N1 빈 탱크(고정 11) | 130 |
| 30 | star | main | L ≥17 · A0 11(고정 3) · N0 빈 탱크(고정 2) · A1 7 · N1 빈 탱크(고정 9) | 91 |
| 31 | base | main | L ≥17 · N0 ≥17 | 13 |
| 31 | star | main | L ≥17 · N0 ≥17 | 13 |
| 32 | base | main | L 9 · N0 11(고정 9) · A1 ≥17 · N1 빈 탱크(고정 6) | 117 |
| 32 | star | main | L 9 · N0 10 · A1 15 · N1 빈 탱크(고정 6) | 97 |
| 33 | base | main | L ≥17 · N0 16 | 13 |
| 33 | star | main | L ≥17 · N0 11 | 11 |
| 34 | base | main | L 9 · N0 14 · A1 ≥17 · N1 11 | 137 |
| 34 | star | main | L 9 · N0 8(고정 3) · A1 9 · N1 7 | 42 |
| 35 | base | main | L 9 · N0 14(고정 13) · A1 ≥17 · N1 8 | 99 |
| 35 | star | main | L 9 · N0 9(고정 7) · A1 11 · N1 9 | 100 |
| 36 | base | main | L ≥17 · N0 ≥17 | 13 |
| 36 | star | main | L ≥17 · N0 ≥17 | 13 |
| 37 | base | main | L ≥17 · N0 ≥17 | 13 |
| 37 | star | main | L ≥17 · N0 11 | 11 |
| 38 | base | main | L ≥17 · N0 ≥17 | 13 |
| 38 | star | main | L ≥17 · N0 10 | 8 |
| 39 | base | main | L 9 · A0 ≥17 · N0 15 | 155 |
| 39 | star | main | L 9 · A0 ≥17 · N0 7 | 86 |
| 40 | base | main | L ≥17 · A0 ≥17 · N0 14 | ? |
| 40 | star | main | L ≥17 · A0 ≥17 · N0 7 | ? |
| 41 | base | main | L 9 · A0 ≥17 · N0 ≥17 | 169 |
| 41 | star | main | L 9 · A0 15 · N0 10 | 125 |
| 42 | base | main | L ≥17 · N0 ≥17 | 13 |
| 42 | star | main | L 7 · N0 6 | 6 |
| 43 | base | main | L 9 · A0 14 · N0 ≥17 | 151 |
| 43 | star | main | L 9 · A0 ≥17 · N0 ≥17 | 169 |
| 44 | base | main | L ≥17 · N0 ≥17 | 13 |
| 44 | star | main | L ≥17 · N0 8 | 8 |
| 45 | base | main | L ≥17 · A0 ≥17(고정 11) · N0 빈 탱크(고정 3) · A1 10 · N1 빈 탱크(고정 8) | 81 |
| 45 | star | main | L ≥17(고정 6) · A0 ≥17(고정 8) · N0 12(고정 4) · A1 8 · N1 빈 탱크(고정 10) | 85 |
| 46 | base | main | L 9 · A0 ≥17 · N0 ≥17 | 169 |
| 46 | star | main | L 9 · A0 ≥17 · N0 16 | 167 |
| 47 | base | main | L ≥17 · N0 ≥17 | 13 |
| 47 | star | main | L ≥17 · N0 6 | 6 |
| 48 | base | main | L ≥17 · N0 ≥17 | 13 |
| 48 | star | main | L ≥17 · N0 9 | 9 |
| 49 | base | main | L ≥17 · N0 ≥17 | 13 |
| 49 | star | main | L ≥17 · N0 7 | 7 |
| 50 | base | main | L ≥17 · N0 ≥17 | 13 |
| 50 | star | main | L ≥17 · A0 9 · N0 빈 탱크(고정 10) | 91 |
| 51 | base | main | L ≥17 · A0 11 · N0 ≥17 | 121 |
| 51 | star | main | L ≥17 · A0 8 · N0 10 | 88 |
| 52 | base | main | L ≥17 · A0 ≥17 · N0 13 | 154 |
| 52 | star | main | L ≥17 · A0 6 · N0 빈 탱크(고정 11) | 63 |
| 53 | base | main | L ≥17 · A0 ≥17 · N0 빈 탱크(고정 8) | 124 |
| 53 | star | main | L ≥17 · A0 8 · N0 10 | 30 |
| 54 | base | main | L ≥17 · A0 9 · N0 11 | 111 |
| 54 | star | main | L ≥17 · A0 ≥17 · N0 8 | 106 |
| 55 | base | main | L ≥17 · N0 11(고정 10) · A1 ≥17 · N1 빈 탱크(고정 6) | 108 |
| 55 | star | main | L ≥17 · N0 12(고정 7) · A1 8 · N1 빈 탱크(고정 9) | 113 |
| 56 | base | main | L ≥17 · A0 15 · N0 14 | 156 |
| 56 | star | main | L ≥17 · A0 15 · N0 7 | 100 |
| 57 | base | main | L ≥17 · A0 ≥17 · N0 9 | 112 |
| 57 | star | main | L ≥17 · A0 15 · N0 11 | 122 |
| 58 | base | main | L ≥17 · A0 15 · N0 8 | 74 |
| 58 | star | main | L ≥17 · A0 9 · N0 7 | 41 |
| 59 | base | main | L ≥17 · A0 ≥17 · N0 빈 탱크(고정 9) | 137 |
| 59 | star | main | L ≥17 · A0 9 · N0 6 | 48 |
| 60 | base | main | L ≥17 · A0 14 · N0 15 | ? |
| 60 | star | main | L ≥17 · A0 8 · N0 8 | 80 |
| 61 | base | main | L ≥17 · A0 15 · N0 11 | 111 |
| 61 | star | main | L ≥17 · A0 11 · N0 12 | 117 |
| 62 | base | main | L ≥17 · A0 15 · N0 ≥17 | 161 |
| 62 | star | main | L ≥17 · A0 ≥17 · N0 ≥17 | 169 |
| 63 | base | main | L ≥17 · A0 10 · N0 ≥17 | 113 |
| 63 | star | main | L ≥17 · A0 7 · N0 10 | 75 |
| 64 | base | main | L ≥17 · A0 9 · N0 8 | 98 |
| 64 | star | main | L ≥17 · A0 7 · N0 11 | 69 |
| 65 | base | main | L ≥17 · N0 13 · A1 ≥17 · N1 13 | 140 |
| 65 | star | main | L ≥17 · N0 ≥17(고정 12) · A1 12 · N1 빈 탱크(고정 9) | 143 |
| 66 | base | main | L 15(고정 13) · A0 13 · N0 7 | 90 |
| 66 | star | main | L ≥17(고정 16) · A0 9 · N0 빈 탱크(고정 4) | 35 |
| 67 | base | main | L ≥17(고정 13) · A0 13(고정 11) · N0 빈 탱크(고정 4) · A1 13 · N1 빈 탱크(고정 6) | 107 |
| 67 | star | main | L ≥17(고정 15) · A0 10 · N0 빈 탱크(고정 1) · A1 ≥17 · N1 빈 탱크(고정 9) | 169 |
| 68 | base | main | L ≥17 · A0 ≥17 · N0 ≥17 | 169 |
| 68 | star | main | L ≥17 · A0 6 · N0 ≥17 | 73 |
| 69 | base | main | L ≥17(고정 10) · A0 9(고정 7) · N0 빈 탱크(고정 1) · A1 9 · N1 빈 탱크(고정 4) | 88 |
| 69 | star | main | L ≥17 · A0 7(고정 5) · N0 빈 탱크(고정 2) · A1 ≥17 · N1 빈 탱크(고정 9) | 169 |
| 70 | base | main | L ≥17 · A0 8(고정 2) · N0 빈 탱크(고정 8) · A1 13 · N1 빈 탱크(고정 7) | 83 |
| 70 | star | main | L ≥17 · A0 7(고정 2) · N0 빈 탱크(고정 5) · A1 7 · N1 빈 탱크(고정 5) | 86 |
| 71 | base | main | L ≥17 · A0 7 · N0 10 | 73 |
| 71 | star | main | L ≥17 · A0 8 · N0 7 | 39 |
| 72 | base | main | L ≥17 · A0 6 · N0 13 | 79 |
| 72 | star | main | L ≥17 · A0 15 · N0 10 | 73 |
| 73 | base | main | L ≥17 · A0 12 · N0 빈 탱크(고정 12) | 121 |
| 73 | star | main | L ≥17 · A0 9 · N0 7 | 38 |
| 74 | base | main | L ≥17 · A0 16 · N0 빈 탱크(고정 6) | 85 |
| 74 | star | main | L 15(고정 8) · A0 9 · N0 빈 탱크(고정 9) | 101 |
| 75 | base | main | L ≥17 · A0 15 · N0 9 | 109 |
| 75 | star | main | L 8(고정 6) · A0 11 · N0 빈 탱크(고정 3) | 42 |
| 76 | base | main | L ≥17 · A0 7 · N0 12 | 85 |
| 76 | star | main | L ≥17 · A0 7 · N0 9 | 52 |
| 77 | base | main | L ≥17 · A0 ≥17 · N0 14 | 152 |
| 77 | star | main | L ≥17 · A0 8 · N0 빈 탱크(고정 5) | 76 |
| 78 | base | main | L ≥17(고정 13) · A0 11 · N0 빈 탱크(고정 4) | 90 |
| 78 | star | main | L ≥17 · A0 7 · N0 빈 탱크(고정 3) | 67 |
| 79 | base | main | L ≥17 · A0 ≥17 · N0 15 | 151 |
| 79 | star | main | L ≥17 · A0 8 · N0 9 | 57 |
| 80 | base | main | L ≥17 · A0 14 · N0 빈 탱크(고정 9) | 106 |
| 80 | star | main | L ≥17 · A0 7 · N0 빈 탱크(고정 4) | 69 |
| 81 | base | main | L ≥17 · N0 14 | 13 |
| 81 | base | tess | L ≥17 · A0 ≥17 · N0 ≥17 | 168 |
| 81 | star | main | L ≥17 · A0 12 · N0 빈 탱크(고정 16) | 127 |
| 82 | base | main | L ≥17 · N0 15 | 13 |
| 82 | base | tess | L ≥17 · A0 ≥17 · N0 ≥17 | 169 |
| 82 | star | main | L ≥17 · N0 6 | 6 |
| 83 | base | main | L ≥17 · A0 ≥17 · N0 14 | 156 |
| 83 | base | tess | L ≥17 · A0 ≥17 · N0 ≥17 | 166 |
| 83 | star | main | L ≥17 · A0 15 · N0 빈 탱크(고정 13) | 156 |
| 84 | base | main | L ≥17 · A0 ≥17 · N0 ≥17 | 167 |
| 84 | base | tess | L ≥17 · A0 12 · N0 9 | 102 |
| 84 | star | main | L ≥17 · A0 ≥17 · N0 8 | 99 |
| 85 | base | main | L ≥17 · N0 8 · A1 ≥17 · N1 8 | 104 |
| 85 | base | tess | L 16 · A0 ≥17 · N0 ≥17 | 169 |
| 85 | star | main | L ≥17 · N0 6 · A1 ≥17 · N1 6 | 78 |
| 86 | base | main | L ≥17 · N0 ≥17 | 13 |
| 86 | base | tess | L ≥17 · A0 ≥17 · N0 ≥17 | 163 |
| 86 | star | main | L ≥17 · N0 빈 탱크(고정 13) | 13 |
| 87 | base | main | L ≥17 · A0 ≥17 · N0 9 | 140 |
| 87 | base | tess | L ≥17 · A0 ≥17 · N0 ≥17 | 169 |
| 87 | star | main | L ≥17 · A0 ≥17 · N0 6 | 55 |
| 88 | base | main | L ≥17 · N0 ≥17 | 13 |
| 88 | base | tess | L ≥17 · A0 ≥17 · N0 ≥17 | 169 |
| 88 | star | main | L ≥17 · N0 8 | 8 |
| 89 | base | main | L ≥17 · A0 ≥17 · N0 16 | 169 |
| 89 | base | tess | L ≥17 · A0 8(고정 6) · N0 9(고정 8) · A1 11 · N1 빈 탱크(고정 8) | 116 |
| 89 | star | main | L ≥17 · A0 ≥17 · N0 빈 탱크(고정 6) | 125 |
| 90 | base | main | L ≥17 · A0 ≥17 · N0 ≥17 | 169 |
| 90 | base | tess | L ≥17 · A0 ≥17 · N0 16(고정 14) · A1 ≥17 · N1 ≥17 | 169 |
| 90 | star | main | L ≥17 · A0 ≥17 · N0 빈 탱크(고정 9) | 137 |
| 91 | base | main | L ≥17 · A0 10(고정 9) · N0 8 · A1 ≥17 · N1 10 | 130 |
| 91 | star | main | L ≥17 · A0 11 · N0 7(고정 5) · A1 ≥17 · N1 10 | 111 |
| 92 | base | main | L ≥17 · A0 ≥17 · N0 9(고정 4) · A1 ≥17 · N1 9 | 117 |
| 92 | star | main | L 14(고정 13) · A0 ≥17 · N0 9(고정 4) · A1 ≥17 · N1 8 | 103 |
| 93 | base | main | L ≥17 · N0 6(고정 2) · A1 8 · N1 10(고정 5) · A2 11 · N2 빈 탱크(고정 6) | 98 |
| 93 | star | main | L ≥17(고정 11) · N0 6(고정 2) · A1 8(고정 7) · N1 12(고정 3) · A2 12 · N2 빈 탱크(고정 9) | 130 |
| 94 | base | main | L ≥17 · A0 ≥17 · N0 11 | 122 |
| 94 | base | tess | L ≥17 · A0 ≥17 · N0 ≥17 | 159 |
| 94 | star | main | L ≥17 · A0 6 · N0 8 | 65 |
| 95 | base | main | L ≥17 · A0 ≥17 · N0 14 | ? |
| 95 | star | main | L ≥17 · A0 8 · N0 8 | 74 |
| 96 | base | main | L ≥17(고정 16) · A0 15 · N0 ≥17 | 148 |
| 96 | star | main | L 12(고정 7) · A0 16 · N0 16 | 149 |
| 97 | base | main | L 13 · A0 ≥17 · N0 14 | 154 |
| 97 | star | main | L ≥17(고정 13) · A0 11 · N0 빈 탱크(고정 3) | 41 |
| 98 | base | main | L ≥17 · A0 ≥17 · N0 ≥17 | 166 |
| 98 | base | tess | L ≥17(고정 15) · A0 ≥17 · N0 16 | 161 |
| 98 | star | main | L ≥17 · A0 ≥17 · N0 12 | 149 |
| 99 | base | main | L ≥17 · A0 16 · N0 빈 탱크(고정 6) | 151 |
| 99 | star | main | L ≥17 · A0 9 · N0 8 | 90 |
| 100 | base | main | L ≥17 · A0 ≥17 · N0 11 | 124 |
| 100 | star | main | L 14 · A0 11 · N0 9 | 101 |
| 101 | base | main | L 12 · A0 ≥17 · N0 8 | 94 |
| 101 | star | main | L 12 · A0 6 · N0 9 | 58 |
| 102 | base | main | L ≥17(고정 16) · A0 13 · N0 14 | 136 |
| 102 | star | main | L ≥17(고정 12) · A0 15 · N0 13 | 157 |
| 103 | base | main | L 9 · A0 ≥17 · N0 ≥17 | 168 |
| 103 | star | main | L 9 · A0 15 · N0 15 | 145 |
| 104 | base | main | L 9 · A0 ≥17 · N0 ≥17 | 169 |
| 104 | base | tess | L ≥17 · N0 8 · A1 ≥17 · N1 ≥17 | 166 |
| 104 | star | main | L 6 · A0 14 · N0 9 | 109 |
| 105 | base | main | L ≥17 · A0 9 · N0 12 | 104 |
| 105 | star | main | L ≥17 · A0 6 · N0 11 | 50 |
| 106 | base | main | L ≥17(고정 10) · A0 9 · N0 8 | 71 |
| 106 | star | main | L 11(고정 7) · A0 9 · N0 6 | 35 |
| 107 | base | main | L 9 · A0 ≥17 · N0 6 | 79 |
| 107 | star | main | L 9 · A0 7 · N0 10 | 63 |
| 108 | base | main | L 11(고정 10) · A0 ≥17 · N0 11 | 116 |
| 108 | base | tess | L ≥17(고정 15) · A0 ≥17 · N0 14(고정 13) · A1 ≥17 · N1 빈 탱크(고정 9) | 143 |
| 108 | star | main | L 6 · A0 14 · N0 8 | 70 |
| 109 | base | main | L 16(고정 13) · A0 ≥17 · N0 15 | 152 |
| 109 | star | main | L 11(고정 10) · A0 10 · N0 8 | 81 |
| 110 | base | main | L 11(고정 10) · A0 ≥17 · N0 ≥17 | 155 |
| 110 | star | main | L 10(고정 8) · A0 9 · N0 9 | 86 |
| 111 | base | main | L ≥17 · A0 ≥17(고정 10) · N0 10 · A1 16 · N1 빈 탱크(고정 9) | ? |
| 111 | star | main | L ≥17 · N0 10(고정 3) · A1 11 · N1 빈 탱크(고정 2) | ? |
| 112 | base | main | L ≥17 · A0 ≥17 · N0 16 · A1 ≥17 · N1 15 | 166 |
| 112 | star | main | L ≥17 · A0 ≥17(고정 8) · N0 10(고정 7) · A1 13 · N1 빈 탱크(고정 9) | 143 |
| 113 | base | main | L ≥17 · A0 ≥17 · N0 8(고정 6) · A1 ≥17 · N1 6 | 76 |
| 113 | star | main | L ≥17 · N0 8 · A1 ≥17 · N1 15 | 163 |
| 114 | base | main | L 13 · A0 10 · N0 9 | ? |
| 114 | base | tess | L ≥17 · N0 16 · A1 ≥17 · N1 8 | ? |
| 114 | star | main | L ≥17 · A0 ≥17 · N0 11 | ? |
| 115 | base | main | L ≥17 · A0 ≥17 · N0 14 | ? |
| 115 | star | main | L ≥17 · A0 10 · N0 6 | ? |
| 116 | base | main | L 10 · A0 ≥17 · N0 빈 탱크(고정 16) | 169 |
| 116 | star | main | L 10 · A0 ≥17 · N0 빈 탱크(고정 12) | 169 |
| 117 | base | main | L 7(고정 3) · A0 ≥17(고정 12) · N0 11(고정 5) · A1 10 · N1 9 | 105 |
| 117 | star | main | L 7(고정 3) · A0 16(고정 7) · N0 9(고정 8) · A1 ≥17 · N1 빈 탱크(고정 14) | 169 |
| 118 | base | main | L ≥17 · A0 13 · N0 빈 탱크(고정 16) | 159 |
| 118 | base | tess | L 10 · A0 ≥17 · N0 ≥17 · A1 ≥17 · N1 16 | 169 |
| 118 | star | main | L ≥17(고정 16) · A0 11 · N0 빈 탱크(고정 10) | 99 |
| 119 | base | main | L ≥17 · A0 10 · N0 ≥17 · A1 ≥17 · N1 빈 탱크(고정 8) | 169 |
| 119 | star | main | L ≥17 · A0 10(고정 9) · N0 ≥17(고정 13) · A1 11 · N1 10 | 108 |
| 120 | base | main | L 16(고정 14) · A0 ≥17 · N0 ≥17 · A1 ≥17 · N1 빈 탱크(고정 13) | ? |
| 120 | star | main | L 14 · A0 13 · N0 ≥17 · A1 ≥17 · N1 14 | ? |
| 121 | base | main | L 16 · A0 ≥17 · N0 ≥17(고정 14) · A1 ≥17 · N1 10 | 117 |
| 121 | star | main | L 16 · A0 13(고정 12) · N0 14 · A1 ≥17 · N1 빈 탱크(고정 9) | 169 |
