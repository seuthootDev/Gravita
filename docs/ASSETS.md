# 에셋 가이드 (SVG)

## 원칙
- 모든 게임 그래픽은 **텍스트 에디터로 직접 작성한 SVG**다. 래스터 이미지, AI 생성 이미지, 키잉 셰이더를 쓰지 않는다.
- 배경은 **투명**이다. `<rect>`로 배경을 칠하지 않는다. 그래야 테두리 문제가 원천적으로 생기지 않는다.
- Godot 임포트 설정: `Texture2D`, `svg/scale`은 필요하면 2.0, 필터는 Linear, 밉맵 off.
  - 스프라이트 노드의 `texture_filter`는 기본값(Linear)으로 둔다.
- 쓰지 않는 기능: SVG 필터(`<filter>`, blur)는 Godot의 SVG 렌더러(ThorVG) 지원이 불안정하다.
  - 글로우는 반투명 원을 겹쳐 흉내 낸다. 그라디언트(linear/radial)는 써도 된다.
  - 그라디언트를 쓴 도형이 Godot에서 통째로 안 그려질 때가 있다(생명체 snail, 다른 렌더러로는 정상). `gradientUnits="userSpaceOnUse"`로 바꾸니 나왔다. SVG 견본은 Godot 화면으로 확인한다.
- 파일 상단에 주석으로 `<!-- gravita: <이름>, <크기>, 원점=중심 -->`을 단다.

## 스타일: "플랫 네온 우주"
- 어두운 배경 위에 **단순한 도형과 1~2단계 음영**을 쓴다.
  - 하이라이트 원호 1개, 그림자 반달 1개 정도로 입체감을 낸다.
  - 외곽선 대신 **밝은 림 라이트**(같은 색상 계열의 밝은 2px 스트로크)를 쓴다.
- 디테일은 적게, 실루엣은 분명하게 한다. 축소해도 형태가 읽혀야 한다(최소 표시 크기 24px).
- **팔레트**

| 토큰 | 색 | 용도 |
|---|---|---|
| `ink` | `#0B1020` | 그림자, 어두운 면 |
| `hull` | `#D8DEE9` | 우주선 동체 |
| `accent` | `#4FD1FF` | 우주선 창, 웜홀, UI 강조 |
| `thrust` | `#FFB547` → `#FF5E3A` | 엔진 불꽃 그라디언트 |
| `goal` | `#7CFFB2` | 목표 지점 |
| `danger` | `#FF4D6D` | 장애물 경고 림, 실패 UI |
| `void` | `#000000` + `#B57BFF` 림 | 블랙홀 |
| 행성 6종 | 아래 표 | |

## 필수 에셋 목록 (T1 산출물)
크기는 SVG `viewBox` 기준이다. 원점은 항상 중심이다. 게임 내 크기는 노드 `scale`로 맞춘다.
**충돌 반경과 시각 반경이 일치**해야 한다. 각 SVG는 "몸체 원 반경" R_svg를 파일 주석에 적고, 노드 `scale = 충돌 반경 / R_svg`로 맞춘다.
표는 `docs/tasks/T1-assets.md` "튜닝 값". 행성 6종은 모두 R_svg=112(링 행성 포함)이라 `PlanetGravity.body_radius`가 scale을 자동 계산한다.
새 에셋은 `scenes/tests/AssetPreview.tscn`에 추가해 한 화면에서 검수한다.

| 파일 | viewBox | 설명 |
|---|---|---|
| `ship/ship.svg` | 64×40 | 기수가 **+X(오른쪽)**를 향한 소형 우주선. 동체 `hull`, 창 `accent` |
| `ship/flame.svg` | 48×24 | 엔진 불꽃(왼쪽으로 뻗음). ship 뒤에 붙인다. 깜빡임은 코드로(scale/alpha) |
| `ship/hull_shark.svg`·`hull_manta.svg` | 64×40 | 스킨 몸체(별 60·120). 윤곽이 상자를 벗어나지 않게. 다른 안 = `_candidates/hull_swallow.svg`·`hull_beetle.svg` |
| `ship/flame_blue·violet·white.svg` | 48×24 | 스킨 불꽃(별 30·90·150) |
| `ship/big/*.svg` | 같은 그림 | 꾸미기 화면 미리보기(가져오기 배율 6). **원본과 내용이 같아야 한다**(RewardRunner `skins`가 확인) |
| `planets/rocky.svg` | 256×256 | 청록 암석 행성 `#3BA7A0` / `#1E5F6B` |
| `planets/gas.svg` | 256×256 | 띠 무늬 가스 행성 `#E0A96D` / `#9C5B3B` |
| `planets/ringed.svg` | 384×256 | 고리 행성 `#8C7BFF`. 고리는 장식이라 충돌 없음 |
| `planets/volcanic.svg` | 256×256 | 용암 균열 `#3A1E1E` + `#FF6A3D` |
| `planets/ice.svg` | 256×256 | 얼음 행성 `#BFE9FF` / `#6FA8DC` |
| `planets/toxic.svg` | 256×256 | 독성 대기 `#9BE15D` / `#3F6B2A` |
| `planets/frost.svg` | 256×256 | 얼음 능력 행성(T30). 흰-하늘 그라디언트 + 결정 면 + 흰 눈송이 마크(일반 `ice`의 금 간 얼음과 구별), R=112 |
| `planets/blaze.svg` | 256×256 | 화염 능력 행성(T30). `#FFF4C2`→`#FFB547`→`#FF5E3A` 밝은 표면 + 빛나는 띠·불꽃 혀(어두운 `volcanic`, 주황 띠 `gas`와 구별), R=112 |
| `planets/magnet.svg` | 256×256 | 자기장 행성(T42). 남색 금속 몸체 + 위 붉은·아래 파란 극 + 극을 잇는 노란 `#FFF27A` 자기력선, R=112. 영역의 도는 자기력선·화살촉은 코드 |
| `space/gas_cloud.svg` | 256×256 | 가스 구름(T42). 가장자리가 투명으로 사라지는 보라-회색 안개 덩어리(방사 그라디언트 원 여럿, 단단한 외곽선 없음 — 행성처럼 보이지 않게), 숨김 원 R=100(scale = radius/100). 흐르는 안개는 코드 |
| `space/sun.svg` | 256×256 | 태양(T58). 흰-노랑-주황 방사 그라디언트 몸체 + 쌀알 무늬·흑점 + 밝은 림, R=112(scale = 80/112). 코로나·홍염은 코드(`Sun._draw`) |
| `planets/sprite.svg` | 256×256 | 붉은 요정 행성(T58). 분홍→진홍→검붉은 그라디언트 + 어두운 띠 + 아래쪽 작은 번개 3가닥, R=112. 부채꼴 영역·번개는 코드 |
| `effects/steam.svg` | 128×128 | 김(T96j, 서리·열 상쇄). 흰-연청 방사 그라디언트 원 6개 겹침 + 옅은 바탕 원 + 흰 물결 선 하나, 덩이 R=48. 렌즈 모양 겹침 안 배치·피어오름은 코드(`SteamVeil.gd`) |
| `space/plasma_storm.svg` | 128×128 | 플라즈마 폭풍(T58). 분홍 `#FF6FD8` 나선 팔 3 + 보라 팔 2 + 반투명 보라 원판 + 흰 핵, 위험 원 R=48(scale = radius/48). 회전·점선 링은 코드 |
| `planets/venus_wind.svg` | 256×256 | 바람 행성(T74, 금성). 크림→황토 그라디언트 + 옆으로 누운 Y자 부드러운 구름 띠, R=112. 도는 바람 고리·화살촉은 코드(`AbilityPlanet` WIND). 직선 바람 띠는 코드 그림(`WindBelt._draw`) |
| `planets/frb_planet.svg` | 256×256 | 전파 돌풍 행성(T76a, FRB). 짙은 남보라 `#4A3C8C`→`#120E30` 몸체 + 가운데 흰-아쿠아마린 `#66FFD9` 방출점 + 동심 물결 원 3겹(바깥 둘은 끊긴 점선) + 아쿠아마린 림, R=112. 예고 호·퍼지는 파면은 코드(`AbilityPlanet._draw_frb`) |
| `planets/jet_blue.svg` | 256×256 | 블루 제트 행성(T80). 짙은 남청 `#2F5FB8`→`#0A1636` 몸체 + 가운데에서 위로 뻗는 흰-파랑 원뿔 + 옅은 구름 띠 2 + `#5CA8FF` 림, R=112. 스프라이트를 빔 방향으로 돌린다(위 = −90°). 빔·화살촉은 코드(`AbilityPlanet._draw_blue`) |
| `planets/jet_giant.svg` | 256×256 | 자이언트 제트 행성(T80). 짙은 자두 `#6E2458`→`#180614` 몸체 + 몸체를 위아래로 꿰뚫는 붉은-보라 `#FF4D9E` 기둥·번개 + 가로 고리 + 림, R=112. 빔 방향으로 돈다. 주기 빔·예고는 코드(`_draw_giant`) |
| `planets/jet_tgf.svg` | 256×256 | TGF 행성(T80). 청회색 `#5A6680`→`#11151F` 뇌운 몸체 + 가운데 흰 네 갈래 섬광 별 + 끊긴 흰 고리 + 갈라지는 번개 3 + 흰 림, R=112. 섬광 영역·예고는 코드(`_draw_tgf`), 잠김 표시는 `TgfLock.gd` |
| `planets/magnetar.svg` | 256×256 | 마그네타(T91). 짙은 남보라 `#4B3A9E`→`#0C0822` 몸체 + 가운데 흰 중성자별 핵(반투명 원 글로우) + 위아래 극을 잇는 흰 쌍극 자기력선 세 쌍 + 자홍 `#FF6BDB` 극 빛 원뿔 + 연보라 `#B8A6FF` 림, R=112. 영역 호·SGR 링·예고는 코드(`_draw_magnetar`) |
| `space/turret_laser.svg`, `turret_shell.svg` | 64×64 | 적 포대(T110a). 같은 청회 육각 받침 `#2A3142`(R=18 꼭짓점, scale 1) + 돔 + 포신 +X(`aim_deg`로 돎). 레이저 = 가는 포신 + `danger` 포구·돔 핵, 봉인탄 = 굵은 포신 + 흰 테 포구·돔 고리(TGF 색). 정해진 선 점선·예고·빔·탄은 코드(`Turret._draw`) |
| `planets/lava.svg`, `planets/ln2.svg` | 256×256 | 강화판 A(T136a), R=112, 프리팹 `Planet_Lava`·`Planet_Ln2`(= 화염·얼음 + `strong`). 용암 = `#FFE08A`→`#F0421E`→`#8A1208` 용암 바다 + 둥근 검은 지각 덩이(주황 테) + 붉은 헤일로 두 겹, 액체질소 = `frost` 실루엣을 흰-연청 `#E6F7FF`으로 + 아래 흰 냉기 원 겹 + 안쪽 림 `#BFE9FF`. 넓은 영역·끊긴 바깥 링은 코드 |
| `space/reflector_boost.svg` | 128×24 | 가속 반사판(T136a), `reflector`와 같은 치수(가로 scale = length/120) + 금 `#FFC94A` 테두리·글로우 + 바깥 화살 무늬 `#E0A020`. 능력 무효면 `modulate`로 회청색(그림만) |
| `space/pulsar_ms.svg`, `space/blue_giant.svg` | 128×128, 256×256 | 강화판 B(T136b). 밀리초 펄서 = `pulsar` 코어 크기 그대로(scale 0.75) + 가는 빛줄기 4줄기(X자, 90° 간격, 흰→자홍 `#FF4FD8`) + 도는 방향 잔상 호 3개 + 흰 코어 → 자홍 `#F23FC8` 끝색(2026-12-17 INBOX 15:35 다시 그림), 코드가 3배 빨리 돌림. 청색 거성 = `sun` 실루엣(R=112, scale 1) 흰 `#FFFFFF`→`#8FB4FF`→`#5A7DFF` + 안쪽 흰 테 하나 더, 코로나·플레어 = 코드(`BlueGiant` 흰-파랑). 능력 무효면 펄서 텍스처를 원본 `pulsar.svg`로 바꿈·거성 코로나 회청(그림만). 태양풍 폭풍 = 코드 그림(`WindBelt` strong: 금빛 화살 간격 ½·흐름 ×2 + 긴 변 바깥 끊긴 금 줄) |
| `space/comet.svg`, `space/blackhole_sm.svg`, `space/dark_nebula.svg` | 96×96, 256×256, 256×256 | 강화판 C(T141a). 혜성 = `asteroid_a` 실루엣 그대로(scale 0.34) + 얼음색 몸통·푸른 코마 원 겹, 꼬리는 코드(`Comet._draw`: 꼭짓점 색 폴리곤 띠 4겹 — 먼지·판정 띠(반폭 그대로, 끝 반원)·안쪽 불꽃·이온 심 — + 상태 없는 불티 28 + 코마 원 3, 연출 시계 `_fx_t` = 프레임 시간·그리기 전용, 2026-12-19 INBOX). 초대질량 = `blackhole` 구조 그대로(코어 R 40, scale 0.6) + 짙은 남보라 강착원반·진홍 가장자리·광환(2026-12-19 사람 B2, 테서랙트 주황과 구분), 판정 고리(반경 180·틈 2개)는 코드. 암흑 성운 = `gas_cloud` 배치 그대로(숨김 R 100) + 거의 검은 보라, 가장자리 빛 테는 코드(숨김 경계) |
| `planets/ln2.svg`, `jet_blue_strong.svg`, `jet_super.svg`, `jet_tgf_strong.svg`, `sprite_giant.svg`, `magnetar_flare.svg`, `magtail.svg`, `space/plasma_hurricane.svg` | 256×256 등 | **2026-12-20 사람: 강화판 색 다시 칠함**(원본보다 짙거나 다른 색 — GIMMICKS 3절 "강화판 그림 원칙"). 모양은 그대로 |
| `planets/frb_rep.svg`, `space/plasma_hurricane.svg` | 256×256, 128×128 | 강화판 D(T141b). 반복 FRB 색 = 짙은 에메랄드·청록(2026-12-20 사람, 그림 v2). 반복 FRB = `frb_planet` 실루엣 그대로 + 더 짙은 몸체·방출점 셋·물결 호 5겹(청록 ↔ 푸른 청록), 퍼지는 파면 3겹은 코드(`AbilityPlanet._draw_frb`, 뒤 겹 `C_FRB_REP`). 허리케인 = `plasma_storm` 실루엣 + 나선 팔 5개·진한 분홍·위험 원 R_svg 48(scale = 위험 반경/48, 무효면 원본 크기), 바깥 회전 고리(옅은 띠 + 경계 링 + 도는 호·화살촉)는 코드(`PlasmaHurricane._draw`). 캐링턴 폭풍 = SVG 없음, `GeoStorm._draw_red`(붉은 아랫단 커튼 + 바깥 붉은 링) |
| `planets/jet_blue_strong.svg`, `planets/jet_super.svg`, `planets/jet_tgf_strong.svg` | 256×256 | 강화판 E(T145a). 원본(`jet_blue`·`jet_giant`·`jet_tgf`) 실루엣·R_svg 112 그대로 + 강화 블루 = 더 넓은 흰 원뿔 둘·흰 테두리 두 줄, 초거대 = 바깥 진홍 넓은 기둥(+ 진홍 선) · 안 붉은-보라 기둥, 강화 TGF = 8갈래 큰 섬광 별·고리 두 겹(끊긴 안 고리 + 바깥 고리)·번개 넷. 빔·기둥·영역·예고는 코드(`AbilityPlanet._draw_blue/_draw_giant/_draw_tgf`, 초거대 바깥 겹 `C_SUPER`) |
| `planets/sprite_giant.svg`, `planets/magnetar_flare.svg`, `planets/magtail.svg` | 256×256 | 강화판 F(T145b). 원본(`sprite`·`magnetar`·`magnet`) 실루엣·R_svg 112 그대로 + 거대 요정 = 번개 가닥 더 많고 진홍, 거대 플레어 = 부푼 몸체·흰 굵은 링, 자기꼬리 = 자기력선 한 겹 더·오로라 빛 꼬리. 부채꼴·거대 링·예고·꼬리 영역은 코드(`AbilityPlanet`) |
| `space/blackhole_redorange.svg`, `space/wormhole_unstable.svg` | 256×256 · 128×128 | 강화판 G(T145c). 원본 `blackhole_orange`(코어 R 40)·`wormhole`(바깥 링 R 56) 실루엣 그대로 + 붉은 주황·원반 한 겹 / 청록·자홍 끊긴 이중 테. 흔들리는 테두리·박자 호·A/B 글자·출구 색(원본 wormhole.svg × `portal_tint`)은 코드 |
| `space/turret_rapid.svg`, `space/turret_gunrev.svg`, `space/turret_cryo.svg` | 64×64 | 강화판 H(T151a). 원본 포대 육각 받침(R=18)·포신 +X 그대로 + 연사 = 짙은 진홍·포신 셋, 역중력 = 짙은 남보라·바깥 화살촉, 극저온 = 짙은 시안·고드름·결정 포구 두 겹. 빔·발수 눈금·탄·행성 링은 코드(`Turret._draw`), 서리 원판은 `CryoFrost.gd` |
| `space/turret_burst.svg`, `space/turret_deploy_strong.svg` | 64×64 | 강화판 I(T151b). 원본 포대 육각 받침(R=18)·포신 +X 그대로 + 확산 봉인 = 짙은 보라·나팔 포신·받침 돌기, 강화 설치 = 짙은 갈색·주황 경고 띠 두 겹·겹화살촉. 탄·터질 자리·터짐·강화 표시는 코드(`Turret._draw`), 아인슈타인 링·자기꼬리 영역은 코드 그림(`EinsteinRing.gd`·`MagtailZone.gd`) |
| `space/rescue_capsule.svg` | 48×48 | 구조 캡슐(T118a). 흰-회 둥근 캡슐 + 주황 테·안테나 + 빈 큰 둥근 창(r 10.2), 몸체 R≈14(scale 1). 창 안 생명체 = 그 칸의 `creatures/*.svg`. 표류 점선·끝 ×·"!" 말풍선·끄는 줄은 코드(`RescueCapsule._draw`) |
| `creatures/*.svg` 12 | 96×96(192px로 그림) | 구조 도감 생명체 v2 — 낯설고 신비한 외계(표 `core/Rescues.gd`, 파일 이름은 옛 뜻 그대로라 모습과 다름). 공통 = 어두운 반투명 막 + 밝은 림 + 안쪽 빛 무늬 + 흰자·눈동자 없는 **빛나는 틈 눈**(크기·높이 서로 다름). **쓰지 않음:** 큰 흰 눈·입·볼터치·귀·발, 지구 동물·흔한 캐릭터 모양. sprout 고리 · twins 갈라진 두 머리 · cyclops 세로 막 틈 · peepers 거품 덩이 눈 일곱 · foxtail 세잎 매듭 · jelly 뾰족한 문 · crystal 떠 있는 조각 · snail 렌즈 판 다섯 · moth 늘어진 막 · star 끝이 말린 세 갈래 · spiky 한쪽 가시 액체 · longneck 빛 달린 가지. `.import` 밉맵 켬(캡슐에서 19px) |
| `space/moon_titan.svg` | 128×128 | 타이탄(T118a, 단원 14 배경 고향 위성). 주황 방사 그라디언트 + 안개 띠 셋·메탄 호수 둘 + 대기 테(반투명 원 겹침), R=56(moon.svg와 같아 Moon 그림만 바꿔 씀) |
| `space/turret_deploy.svg` | 64×64 | 기믹 설치탄 포대(T118b). T110a 육각 받침을 어두운 황갈 `#2E2C24`로 + 넓은 박격포 포신 + 노랑·검정 경고 띠 포구 + 노랑 핵에 검정 "!". 탄(노랑 + 검정 "!")·착탄 점선 원·설치될 기믹 아이콘·남은 시간 테두리는 코드(`Turret._draw`) |
| `space/blackhole_orange.svg` | 256×256 | 주황 블랙홀(T126a, 테서랙트 입구). `blackhole.svg`와 같은 틀(코어 R 40, scale 0.6 = 24)에 주황 원반 `#FF8A2A`·`#FFD29A` + 코어 안 흐린 고리. 영향권 링은 코드 보라(같은 중력 = 같은 색) |
| `effects/orange_veil.svg` | 128×128 | 오렌지 요소 테(T126a): 주황 원 테 + 눈금 여덟 + 45° 사각. 요소 반경에 맞춰 `StageBase._orangeify`가 scale, 요소는 주황 modulate. 방 격자·포인트 기호·윤곽 점선·층 표시는 코드 |
| `space/turret_freeze.svg`, `ally_tanker.svg` | 64×64 | T110b. 빙결 포대 = T110a 육각 받침 + 연청 포신·육각 결정 포구·돔 핵. 아군 급유선 = 길쭉한 흰-초록 배(기수·발사관 +X, 초록 연료 탱크, 지느러미) — 둥근 천체·육각 포대와 다른 실루엣. 탄(결정·캡슐)·예고·점선은 코드(`Turret._draw`), 멈춘 우주선 얼음 껍질은 `IceShell.gd` |
| `space/milkyway_gate.svg` | 96×96 | 은하수 길 입구(T64). 연보라 `#B8B0FF` 별빛 고리 R=30 + 흰 점선 + 가운데 네 갈래 별 + 둘레 별 점 5(scale = 입구 반경 20 × 1.15 / 30). 띠·흐르는 별 점·출구 화살촉은 코드(`MilkyWay._draw`) |
| `space/moon.svg` | 128×128 | 회색 위성. 크레이터 3~4개 |
| `space/asteroid_a.svg`, `asteroid_b.svg` | 96×96 | 불규칙한 다각형 암석, 서로 다른 실루엣 |
| `space/debris.svg` | 64×64 | 금속 파편. `danger` 림 |
| `space/hazard_ring.svg` | 64×64 | 위험물 뒤에 겹치는 `danger` 점선 경고 링(T9, 소행성 프리팹) |
| `space/star_pickup.svg` | 64×64 | 스테이지 별(T11). `#FFD34D` 별 + 반투명 원 글로우, R_svg=18, 충돌 반경 16 |
| `space/satellite.svg` | 128×96 | 인공위성(본체 + 태양전지판 2장) |
| `space/sat_relay.svg` | 48×48 | 통신 위성(T122). 금빛 몸체 R=7 + 흰 접시(−X, `face_orbit`로 행성을 봄) + 위아래 작은 패널 + 바깥쪽 붉은 비콘, scale 1 |
| `space/sat_station.svg` | 80×48 | 소형 우주정거장(T122). 흰 바퀴 고리 R=14(바깥) + 십자 살 + 흰 허브 + 금빛 모듈 둘 + 좌우 태양전지판(장식), 천천히 자전, scale 1 |
| `space/sat_telescope.svg` | 64×40 | 우주 망원경(T122). 은빛 통(몸체 R=9) + +X 입구(어두운 타원 + 열린 뚜껑, `face_orbit`로 바깥을 봄) + 위아래 패널, scale 1 |
| `space/sat_sail.svg` | 56×56 | 태양 돛(T122). 반투명 금빛 큰 마름모 막(장식) + 진한 안쪽 마름모(몸체 R=11) + 흰 돛대 + 작은 핵, 천천히 자전, scale 1 |
| `space/blackhole.svg` | 256×256 | 검은 코어 + 보라 강착원반 링(타원). 코어 반경을 문서화 |
| `space/wormhole.svg` | 128×128 | `accent` 소용돌이 링 3겹. 회전은 코드로 |
| `space/wormhole_amber.svg` | 128×128 | 두 번째 웜홀 쌍(T18). `wormhole.svg`와 같은 모양, `thrust` 주황 `#FFB547` |
| `space/pulsar.svg` | 128×128 | 펄서(T23). 흰-파랑 코어 R=24(scale 0.75 → 18) + 위아래 빔(장식, 회전은 코드). 영향권 링은 코드가 그린다 |
| `space/reflector.svg` | 128×24 | 반사판(T23). 금속 그라디언트 판 120×8 + `accent` 윗선. 가로 scale = length/120 |
| `space/charger.svg`, `charger_empty.svg` | 96×96 | 충전 정거장(T23) 찬/빈. 링 R=40(scale 0.5 → 20) + 가운데 `thrust` 주황 칸·번개 / 빈 칸은 회색 |
| `ui/item_gravity_up.svg`, `item_gravity_down.svg` | 48×48 | 아이템 아이콘(T20). 원형 `ink` 배지 + 작은 행성 + 화살표 4개(강화 = 안쪽·`thrust` 주황 `#FFB547`, 약화 = 바깥쪽·`accent`). HUD 버튼 26px, 걸린 천체 옆 26px |
| `ui/item_gravity_off.svg`, `item_gravity_invert.svg` | 48×48 | 아이템 아이콘(T29). 제거 = 회색 `#9AA4B2` 배지 + 행성 + 끊긴 영향권 점선 + 사선. 역중력 = 분홍 `#FF6FD8` 배지 + 행성에서 뻗어 나가는 화살표 4개(약화의 테두리 화살촉과 달리 대가 있다) |
| `ui/item_ability_off.svg` | 48×48 | 아이템 아이콘(T36 능력 무효). 라임 `#B8F04A` 배지 + 행성 + 눈송이(왼쪽 위)·불꽃(오른쪽 아래) + 라임 사선 |
| `ui/item_fuel_boost.svg`, `item_shield.svg` | 48×48 | 우주선 아이템 아이콘(T56). 연료 1.5배 = 주황 `#FFB547` 배지 + 연료 탱크(아래 칸 꽉, 위 반 칸 흐림) + 오른쪽 위 화살표. 보호막 = 페리윙클 `#A9B3FF` 배지 + 우주선 실루엣 + 감싼 고리(오른쪽 위 금). 보호막 연출은 SVG가 아니라 `ShieldBubble.gd` `_draw` |
| `ui/goal.svg` | 96×96 | `goal` 색 동심원 비콘 + 깃발/별 마크 |
| `ui/star_on.svg`, `ui/star_off.svg` | 48×48 | 별점 |
| `ui/lock.svg` | 48×48 | 잠긴 스테이지 |
| `ui/arrow.svg` | 32×32 | 화면 밖 Goal 방향 표시 |
| `ui/logo.svg` | 640×160 | "GRAVITA" 로고. 글자는 `<path>`로 그린다(폰트 의존 금지). 행성 궤도 모티프 |

## 행성 프리팹 매핑 (T1에서 20개를 6개로 축소)
`Planet_Rocky.tscn`, `Planet_Gas.tscn`, `Planet_Ringed.tscn`, `Planet_Volcanic.tscn`, `Planet_Ice.tscn`, `Planet_Toxic.tscn`.
모두 `PlanetGravity.gd`를 쓴다. 크기는 인스턴스의 `body_radius` export로 조정한다(T1에서 추가, 스프라이트·충돌 동시 갱신).

## 검수 체크리스트 (에셋 추가·수정 시)
- [ ] 투명 배경이고 사각 테두리나 헤일로가 없다 (게임 스크린샷으로 확인)
- [ ] 원점이 중심이고, 충돌 원과 시각 원이 일치한다
- [ ] 24px로 축소해도 무엇인지 알 수 있다
- [ ] 팔레트 토큰을 지켰다

## 사람 선택 대기(나중에) (2026-12-11 사람 결정 — 에셋 선택으로 루프를 멈추지 않음)
루프가 새 에셋이 필요하면 이 문서 스타일로 후보를 2개 안팎 만들고, 게임 스크린샷으로 비교해 **추천안을 바로 적용**한 뒤 계속 간다. 사람은 편할 때 보고 다른 후보로 바꾸라고 INBOX에 적거나 그대로 둔다.
- **쓰는 법:** `- [T<n>] 파일 — 용도 · 후보(파일·한 줄 차이) · 추천 이유 · 바꾸는 법(어느 씬·스크립트의 무엇을 바꾸는지)`. 안 고른 후보 SVG는 `assets/svg/_candidates/`에 둔다(게임에서 안 씀).
- 이 목록이 생기기 전 항목(T62~T96j)은 `docs/PROGRESS.md` "에셋 선택 대기"에 그대로 있다.

- [T110a] `space/turret_laser.svg`·`turret_shell.svg` — 적 포대 몸체 · 후보 A 육각 받침(적용) / B 둥근 돔(`_candidates/turret_*_round.svg`) · 추천 이유: 둥근 몸체는 "크기 = 중력"인 천체로 읽힘, 육각은 중력 없는 구조물로 읽히고 24px에서도 포신 방향이 보임(`docs/screenshots/T110a-turrets.png` 오른쪽 위 비교) · 바꾸는 법: `Turret_Laser.tscn`·`Turret_Shell.tscn`의 `Body` 텍스처
- [T110b] `space/turret_freeze.svg`·`ally_tanker.svg` — 빙결 포대·아군 급유선 몸체 · 빙결: A 육각 받침(적용) / B 둥근 돔(`_candidates/turret_freeze_round.svg`, T110a 후보 B와 짝) · 급유선: A 길쭉한 배(적용) / B 네모 화물선 + 탱크 둘(`_candidates/ally_tanker_hauler.svg`) · 추천 이유: 빙결은 T110a와 같은 받침이라 "적 포대 한 가족"으로 읽힘(T110a를 B로 바꾸면 이것도 B). 급유선 A는 24px에서도 기수 방향이 보이는 "배"이고, B는 네모 몸체가 충전 정거장·구조물로 읽힘(cairosvg 96px·32px 나란히 비교) · 바꾸는 법: `Turret_Freeze.tscn`·`Ally_Tanker.tscn`의 `Body` 텍스처
- [T118a] `space/rescue_capsule.svg`·`moon_titan.svg` — 구조 캡슐·단원 14 배경 위성 · 캡슐: A 둥근 캡슐 + 큰 창(적용) / B 가로 알약 구명정 + 위쪽 유리 돔(`_candidates/rescue_capsule_pill.svg`) · 타이탄: A 안개 띠 + 호수(적용) / B 띠 없이 북쪽 호수 셋(`_candidates/moon_titan_lakes.svg`) · 추천 이유: 캡슐 A는 생명체 얼굴이 창 한가운데라 24px에서도 "누가 타 있다"가 읽히고 둥근 몸이 표류 방향과 상관없이 같아 보임(B는 기울면 어색, 끌려올 때 우주선 꼬리와 실루엣이 겹침). 타이탄 A의 띠가 "두꺼운 대기 = 타이탄"을 보여 주고 회색 달·주황 행성과 구별됨 · 바꾸는 법: `Rescue_Capsule.tscn`의 `Body` 텍스처, 타이탄은 쓰는 스테이지 Moon 노드의 그림 텍스처
- [T122] `space/sat_relay.svg`·`sat_station.svg`·`sat_telescope.svg`·`sat_sail.svg` — 인공위성 4종 · 정거장: A 바퀴 고리 + 허브(적용) / B 십자 모듈(`_candidates/sat_station_truss.svg`) · 추천 이유: 고리는 24px에서도 "정거장"으로 읽히고 다른 셋(네모·통·마름모)과 실루엣이 가장 다름, 십자는 기본 위성 몸체와 비슷함 · 나머지 셋은 후보 하나(종류마다 실루엣이 달라 비교 대상이 서로임) · 바꾸는 법: `scenes/objects/space_objects/Obstacle_SatStation.tscn`의 텍스처 경로를 후보로
- [T118b] `space/turret_deploy.svg` — 기믹 설치탄 포대 몸체 · A 육각 받침 + 넓은 포신 + 경고 띠 포구(적용) / B 둥근 받침 + 노랑 돔 + 짧은 포구 둘(`_candidates/turret_deploy_dome.svg`) · 추천 이유: A는 다른 포대(T110a·T110b)와 같은 육각 받침이라 "적 포대 가족"으로 읽히고, 노랑·검정 경고 띠가 32px에서도 "설치탄 = 노랑"을 바로 알려 줌(B 돔은 노랑 면이 커서 Goal·별 같은 보상 물체로 보일 수 있음) · 바꾸는 법: `Turret_Deploy.tscn`의 `Body` 텍스처
- [T126a] `space/blackhole_orange.svg` — 주황 블랙홀(테서랙트 입구) 몸체 · A 주황 강착 원반 + 검은 코어 + 코어 안 흐린 고리(적용) / B 원반 + 코어 안 빛 줄 격자 사각 테(`_candidates/blackhole_orange_grid.svg`) · 추천 이유: A는 보라 블랙홀과 실루엣이 같아 "같은 블랙홀 등급(같은 중력)인데 색만 다름"이 바로 읽히고, 격자 무늬는 방(테서랙트)에서 처음 보여 주는 편이 놀라움이 큼(B는 32px에서 코어 격자가 뭉개짐) · 바꾸는 법: `BlackHole_Orange.tscn`의 `Sprite2D` 텍스처. `effects/orange_veil.svg`(오렌지 요소 빛 줄 격자 테)는 후보 하나 — 바꾸려면 `StageBase._orangeify`의 텍스처
- [T136a] `planets/lava.svg`·`planets/ln2.svg`·`space/reflector_boost.svg` — 강화판 A(용암·액체질소·가속 반사판) 몸체 · 용암: A 밝은 용암 바다 + 둥근 검은 지각 덩이(적용) / B 검은 다각형 판 타일 + 가는 금(커밋 99b0e62의 `lava.svg`) · 추천 이유: B는 작게 보면 축구공처럼 읽혔다(스크린샷 검수), A는 화염(`blaze`)보다 붉고 어두우면서 용암이 흐르는 게 보인다. 액체질소 = `frost` 실루엣을 더 희게 + 아래 냉기 원 겹 + 안쪽 림 하나 더, 가속 반사판 = `reflector` + 금 테두리·금 글로우·바깥 화살 무늬(후보 하나). 영역의 끊긴 바깥 링(강화 표시)은 코드(`AbilityPlanet._draw_strong_mark`) · 바꾸는 법: 세 SVG를 고치고 `filesystem_manage(write_text)`로 다시 쓴다(ASSETS 원칙·`<filter>` 금지), 비교 화면 `docs/screenshots/T136a-strong-a.png`.
- [T136b] `space/pulsar_ms.svg`·`space/blue_giant.svg` — 강화판 B(밀리초 펄서·청색 거성) 몸체 · 후보 하나씩(원본 실루엣 + 색 극단·겹 하나, 스펙 7절 방식) — 펄서는 처음 안(가는 흰 빛줄기 + 청록 겹)이 원본과 거의 같아 보여 사람 지시(2026-12-17 15:35)로 4줄기 X·잔상 호·자홍으로 다시 그림, 거성은 흰-파랑 · 추천 이유: 원본과 나란히 둔 스크린샷(`docs/screenshots/T136b-strong-b*.png`)에서 강화판이 한눈에 갈리고 능력 무효 모습(원본 색 쪽)과도 갈림 · 바꾸는 법: SVG 파일만 바꾸고 `write_text`로 다시 import(프리팹 `Pulsar_Ms`·`BlueGiant`의 텍스처 경로 그대로). 태양풍 색은 `WindBelt.gd` `C_SOLAR`·`C_SOLAR_ARROW`
- [T141a] `space/comet.svg`·`space/blackhole_sm.svg`·`space/dark_nebula.svg` — 강화판 C 몸체 · 후보 하나씩(원본 실루엣 + 색 극단·겹 하나, 스펙 7절 방식) · 추천 이유: 원본 옆에서 "같은 것, 더 위험함"이 읽힘(스크린샷 `docs/screenshots/T141a-strong-c*.png`) · 바꾸는 법: SVG만 바꾸고 `write_text`로 다시 import(크기·중심 그대로)
- [T141b] `planets/frb_rep.svg`·`space/plasma_hurricane.svg` (+ 캐링턴 코드 그림 `GeoStorm._draw_red`) — 강화판 D 몸체 · 후보 하나씩(원본 실루엣 + 색 극단·겹 하나, 스펙 7절 방식) · 추천 이유: 원본 옆에서 "같은 것, 더 겹침/넓음"이 읽힘(스크린샷 `docs/screenshots/T141b-strong-d*.png`) · 바꾸는 법: SVG만 바꾸고 `write_text`로 다시 import(크기·중심 그대로), 캐링턴 색은 `GeoStorm.C_RED`
- [T145a] `planets/jet_blue_strong.svg`·`jet_super.svg`·`jet_tgf_strong.svg` — 강화판 E 몸체 · 후보 하나씩(원본 실루엣 + 스펙 그림 줄: 흰 원뿔 둘 / 기둥 두 겹 자두 → 진홍 / 큰 섬광 별 + 고리 두 겹) · 추천 이유: 원본 옆에서 같은 행성의 센 판으로 읽히고, 코드 빔 그림(흰 심·진홍 겹·두 겹 링)과 색이 같음(스크린샷 `docs/screenshots/T145a-strong-e*.png`) · 바꾸는 법: SVG만 바꾸고 `write_text`로 다시 import(크기·중심 그대로), 코드 색은 `AbilityPlanet.C_SUPER`·`C_BLUE_HOT`
- [T145b] `planets/sprite_giant.svg`·`magnetar_flare.svg`·`magtail.svg` — 강화판 F 몸체 · 후보 하나씩(원본 실루엣 + 스펙 그림 줄: 번개 가닥 더 많은 진홍 / 부푼 몸체 + 흰 굵은 링 / 자기력선 겹 + 오로라 빛 꼬리) · 추천 이유: 원본 옆에서 같은 천체의 센 판으로 읽히고, 코드 그림(진홍 넓은 부채꼴·흰 거대 링·청록 꼬리 물방울)과 색이 같음(스크린샷 `docs/screenshots/T145b-strong-f*.png`) · 바꾸는 법: SVG만 바꾸고 `write_text`로 다시 import(크기·중심 그대로), 코드 그림은 `AbilityPlanet._draw_sprite/_draw_flare/_draw_magtail`
- [T145c] `space/blackhole_redorange.svg`·`space/wormhole_unstable.svg` — 강화 테서랙트 입구·불안정 웜홀 입구 · 후보 하나씩(원본 실루엣 + 붉은 주황·바깥 원반 한 겹 / 청록·자홍 두 색 끊긴 이중 테) · 추천 이유: 원본 옆에서 같은 것의 센 판으로 읽히고, 코드 색(색조 `BodyClass.TESS_STRONG_TINT`, 출구 A 청록·B 자홍 `WormholeEndpoint.C_A`·`C_B`)과 같음(스크린샷 `docs/screenshots/T145c-strong-*.png`) · 바꾸는 법: SVG만 바꾸고 `write_text`로 다시 import(크기·중심 그대로)
- [T151a] `space/turret_rapid.svg`·`turret_gunrev.svg`·`turret_cryo.svg` — 강화판 H 포대 몸체 · 후보 하나씩(원본 받침 + 스펙 그림 줄: 포신 셋 진홍 / 남보라 바깥 화살촉 / 시안 고드름) · 추천 이유: 원본 옆에서 같은 포대의 센 판으로 읽히고 코드 그림(진홍 빔·보라 링·시안 서리)과 색이 같음(스크린샷 `docs/screenshots/T151a-strong-h*.png`) · 바꾸는 법: SVG만 바꾸고 `write_text`로 다시 import(크기·중심 그대로), 코드 색은 `Turret.C_RAPID`·`C_GUN_REV`·`C_CRYO`
- [T151b] `space/turret_burst.svg`·`turret_deploy_strong.svg` — 강화판 I 포대 몸체 · 후보 하나씩(원본 받침 + 보라 나팔 포신 / 갈색·주황 겹화살촉) · 추천 이유: 원본과 같은 포대의 센 판으로 읽히고 코드 그림(보라 터짐·주황 테두리)과 색이 같음(스크린샷 `docs/screenshots/T151b-strong-i*.png`) · 바꾸는 법: SVG만 바꾸고 `write_text`로 다시 import(크기·중심 그대로), 코드 색은 `Turret.C_BURST`·`C_DEPLOY_STRONG`
- [T161a] `space/blackhole_collapse.svg` — 붕괴 블랙홀(150) · 후보 하나(목업 A 그대로: 검은 몸 + 주황 ACC 테두리·기운 강착원반·안쪽 소용돌이 선, 글로우 = 반투명 원) · 추천 이유: 사람이 정한 150 초강화판 테마(설계 문서 끝 절)를 그대로 따르고 초대질량(남보라)과 한눈에 다름 · 바꾸는 법: SVG만 고치고 `filesystem_manage(write_text)`로 다시 쓰기(몸 반지름 100 = 지평선 유지)
- [T161b] `space/reflector_hyper.svg` — 초가속 반사판(150) · 후보 하나(가속 반사판 치수 그대로, 검은 판 + 주황 ACC 테두리·글로우 겹 + 겹화살 셋) · 추천 이유: 150 테마(검은 몸 + 주황)를 따르고 금색 가속 반사판과 색으로 구분, 화살 셋 = 한 단계 더 셈 · 바꾸는 법: SVG만 고치고 `filesystem_manage(write_text)`(128×24, 판 120×8 유지)
- [T161c] `space/wormhole_collapse.svg` — 붕괴 웜홀 입구(150) · 후보 하나(불안정 웜홀 크기 그대로, 검은 소용돌이 + 주황 ACC 테·안쪽 주황 호 + 출구 셋 색 세 토막 바깥 테) · 추천 이유: 150 테마(검은 몸 + 주황)이고 세 토막이 "출구 셋"을 그림으로 알림, 출구 끝점은 원본 그림 + 색조(C = 주황) · 바꾸는 법: SVG만 고치고 `filesystem_manage(write_text)`(128×128, 바깥 링 R 56 유지)
- [T161e] `space/comet_collapse.svg` — 빨려 드는 혜성 머리(150) · 후보 하나(comet.svg와 같은 실루엣·크기, 검은 핵 + 주황 ACC 테 + 주황 코마 겹) · 추천 이유: 150 테마(검은 몸 + 주황)이고 원본 혜성과 같은 모양이라 "혜성의 한 단계 위"가 읽힘, 꼬리 색(흰 주황 → 주황 → 적갈)은 `Comet.gd` H_* 상수 · 바꾸는 법: SVG를 고치고 `filesystem_manage(write_text)`로 import, 꼬리 색은 H_HOT·H_TEAL·H_COOL·H_VIOLET
- [T161i] `space/blue_giant_collapse.svg` — 조석 거성 몸(150) · 후보 하나(blue_giant.svg와 같은 실루엣·크기, 검은 몸 + 주황 ACC 테·반점) · 추천 이유: 150 테마(검은 몸 + 주황), 원본 거성과 같은 모양이라 "청색 거성의 한 단계 위"가 읽히고 물방울 코로나(주황, `BlueGiant.gd` C_T_*)가 블랙홀 쪽을 가리킴 · 바꾸는 법: SVG를 고치고 `filesystem_manage(write_text)`로 import, 코로나 색은 C_T_CORONA·EDGE·HOT
- [T161f] (코드 그림, SVG 없음) `WindBelt.gd` hyper — 강착류 띠(150) · 후보 하나(검은 띠 0.72 + 주황 ACC 테·끊긴 줄·화살, 블랙홀 쪽 호) · 추천 이유: 150 테마(검은 몸 + 주황), 원본 태양풍(주황 띠)과 같은 말투에 휨·검은 바탕이 더해져 "한 단계 위"가 읽힘 · 바꾸는 법: `WindBelt.gd` `C_HYPER_BAND`·`_draw` hyper 가지
- [T161h] `space/plasma_hurricane_collapse.svg`·`planets/jet_collapse.svg` — 150 장식 허리케인·자이언트 제트 · 후보 하나(허리케인 = 주황 외곽선 + 검은 심 팔 다섯 + 흰-주황 눈, 제트 = jet_super 실루엣을 검은 몸·검은 기둥 + 주황 가장자리; 빔·고리는 코드) · 추천 이유: 붕괴 블랙홀(검은 구멍 + 기울어진 닫힌 원반)과 밝은 눈·둥근 열린 나선으로 갈림 · 바꾸는 법: 두 SVG 고치고 `filesystem_manage(write_text)`, 코드 색 = `PlasmaHurricane` `C_RING_HOT_C`·`AbilityPlanet` `C_JET_BLACK`·`C_JET_HOT_C`
- [T161d] `space/blackhole_tess_collapse.svg` — 150 초강화 이중 테서랙트 문 · 후보 하나(검은 코어 + 주황 ACC 테 + 기운 정사각 두 겹·모서리 줄 = 테서랙트 입방체) · 추천 이유: 붕괴 블랙홀(기운 납작 타원 원반)과 모양으로 갈리고 일반·강화 문(주황 원반)과도 한눈에 다름 · 바꾸는 법: 같은 이름 SVG를 고치고 `filesystem_manage(write_text)`(코어 반경 40, scale 0.6)
- [T161g] `assets/svg/planets/sprite_black.svg` — 검은 요정(150) 몸체 · 후보 하나(sprite_giant 실루엣을 검은 몸 + 주황 ACC 테, 번개 가닥 다섯 = 주황 외곽선 + 검은 심; 부채꼴은 코드: 검은 반투명 면 + 주황 경계, 번개 = 주황 굵은 선 위 검은 가는 선) · 추천 이유: 사람 그림 지시(INBOX 01:20 "검은 번개 + 주황 외곽선") 그대로, 거대 요정(진홍)과 나란히 놓아도 모양은 같고 색만 150 테마라 "한 단계 위"가 읽힘 · 바꾸는 법: SVG 교체 + `AbilityPlanet._draw_sprite` black 가지
- [T161b] `planets/magnetar_collapse.svg` — 붕괴 마그네타(150) · 후보 하나(거대 플레어 마그네타 실루엣을 검은 몸 + 주황 자기력선·극 빛·흰-주황 핵으로) · 추천 이유: 실루엣이 같아 마그네타로 읽히고 색만 150 테마, 링·영역 코드 그림도 주황으로 맞춤 · 바꾸는 법: SVG만 고치고 `filesystem_manage(write_text)`(256×256, 몸 R 112 유지)
- [INBOX 2026-12-21] `creatures/*.svg` 12마리 v2 + 구조 도감 화면(`ui/RescueBook`) — 구조 도감 생명체 · 후보: 옛 마스코트 묶음(커밋 `b617220`, 사람이 너무 귀엽다고 함) / 낯선 외계 묶음(적용) · 추천 이유: 지구 동물·마스코트로 읽히지 않고, 실루엣 12개가 도감과 캡슐 창 19px에서 서로 구별됨(`docs/screenshots/INBOX-rescue-12creatures.png`) · 바꾸는 법: SVG를 같은 이름으로 바꾸고 `write_text`로 다시 import, 이름은 `strings.csv` `CREATURE_nn`, 순서·칸·아이템은 `core/Rescues.gd`
- [TCa] `planets/earth.svg` — 엔딩 크레딧 끝 지구 · 후보 하나(파란 바다 방사 그라디언트 + 추상 대륙 넷·사막 하나·흰 구름 띠·극지 + 반투명 원 세 겹 대기, 필터 없음) · 추천 이유: 앞 행성들과 같은 외곽선·평면 칠이라 한 세계로 읽히고 한눈에 지구 · 바꾸는 법: 이 SVG 내용만 바꿈(`scenes/ui/Credits.gd` `EARTH_TEX`·`EARTH_SCALE`)
- [TCa] 크레딧 곡 — `credits_rise.ogg` 직접 합성(사람 승인 2026-12-30: 조용히 시작해 끝에 웅장) · 바꾸는 법: `tools/sfx/make_credits.py`(절정 = 카드, `Credits.gd` 시간에 맞춤) 또는 `scenes/core/Audio.gd` `MUSIC["credits"]` 경로 + `assets/audio/CREDITS.md` 줄
