class_name BodyClass
extends RefCounted

## 천체 크기 등급 = 고정 물리 (PLAN 게임 규칙, T15b). 물리 값과 중력장 링 색의 유일한 출처.
## 스테이지는 등급만 고른다. 값을 덮어쓰지 않는다(loop/checks.sh C10).
## 최대 가속 = strength / min_dist². 링 색: 약함 흰색 → 파랑 → 남색 → 보라(블랙홀).

enum Size { SMALL, MEDIUM, LARGE }

## 관대한 충돌(T15c): 위험 판정은 그림이 확실히 겹칠 때만. 천체 충돌 반경 = 그림 반경 × HITBOX_SCALE.
const HITBOX_SCALE := 0.85
## 우주선 선체(위험물이 보는 몸) = 캡슐(사람 결정 2026-12-03). 축 = 앞코-꼬리(우주선 회전을 따라감).
## 선체 그림(0.6배)은 x -13.8~17.4, y ±5.7 → 살짝 작게: 반지름 5, 전체 길이 28, 중심 x +1.5(앞코 쪽).
const SHIP_HULL_RADIUS := 5.0
const SHIP_HULL_LENGTH := 28.0
const SHIP_HULL_OFFSET_X := 1.5
## 우주선 Reach(Goal·별·웜홀이 보는 Area, 층 비트 4) 반경. 유리한 판정이라 줄이지 않는다(T15c 전 몸 반경과 같다).
const SHIP_REACH_RADIUS := 18.0
const REACH_LAYER := 4
## T126a 테서랙트 방 포인트 판정 반경(Goal과 같은 26, + Reach 18 = 44). 시뮬 sim32와 같은 값.
const TESS_POINT_R := 26.0
## T145c 강화 테서랙트: 주황 그림 전부에 곱하는 붉은 주황 색조(주황 (1, .66, .30) → (1, .42, .21)). 규칙은 원본 그대로.
const TESS_STRONG_TINT := Color(1.0, 0.64, 0.70)
## T161d 초강화 이중 테서랙트: 문 B가 층 2 frame 0부터 붕괴 블랙홀 중심으로 끌려가는 시간(초, s = min(f/pull_f, 1)²). 시뮬 sim44 tess['pull'].
const TESS_HYPER_PULL_S := 8.0
## T145c 불안정 웜홀: 출구 A/B가 swap_period마다 swap_open씩 번갈아 열린다(입구 export 기본값).
const WORM_SWAP_PERIOD := 240
const WORM_SWAP_OPEN := 120
## T161c 붕괴 웜홀(150 초강화판): 출구 A·B·C가 이 길이씩 돌아가며 열린다(주기 240 = 80 × 3, 박자 × 2/3).
const WORM_HYPER_OPEN := 80
## T161c 붕괴 웜홀 끝점이 붕괴 블랙홀에 삼켜지는 몸 반지름(= 판정 반경 22).
const WORM_HYPER_BODY := 22.0

# body: 충돌·시각 반경, radius: 영향권, strength, min_dist, color/width: 링
const PLANET := {
	Size.SMALL: {"body": 40.0, "radius": 200.0, "strength": 2_700_000.0, "min_dist": 60.0,
		"color": Color(0.55, 0.85, 1.0, 0.85), "width": 2.0},
	Size.MEDIUM: {"body": 50.0, "radius": 240.0, "strength": 6_750_000.0, "min_dist": 60.0,
		"color": Color(0.33, 0.55, 1.0, 0.92), "width": 2.5},
	Size.LARGE: {"body": 62.0, "radius": 280.0, "strength": 13_500_000.0, "min_dist": 60.0,
		"color": Color(0.4, 0.42, 1.0, 0.98), "width": 3.0},
}

const MOON := {
	Size.SMALL: {"body": 10.0, "radius": 90.0, "strength": 400_000.0, "min_dist": 40.0,
		"color": Color(0.9, 0.92, 0.96, 0.45), "width": 1.5},
	Size.MEDIUM: {"body": 14.0, "radius": 110.0, "strength": 700_000.0, "min_dist": 40.0,
		"color": Color(0.93, 0.95, 1.0, 0.65), "width": 1.75},
	Size.LARGE: {"body": 18.0, "radius": 130.0, "strength": 1_100_000.0, "min_dist": 40.0,
		"color": Color(1.0, 1.0, 1.0, 0.85), "width": 2.0},
}

const BLACK_HOLE := {"body": 24.0, "radius": 300.0, "strength": 18_000_000.0, "min_dist": 40.0,
	"color": Color(0.82, 0.45, 1.0, 0.92), "width": 3.0}

## 단원 2 오브젝트(T23). 펄서는 한 종류(등급처럼 고정). 세기는 Medium과 Large 행성 사이, 링 색도 그 사이.
## 켜짐·꺼짐 길이와 위상만 스테이지가 정한다(Pulsar.gd export).
const PULSAR := {"body": 18.0, "radius": 260.0, "strength": 9_000_000.0, "min_dist": 60.0,
	"color": Color(0.36, 0.5, 1.0, 0.95), "width": 2.75}
## 반사판: 판 반두께(접촉 = 선체 반지름 + 이 값), 반사 뒤 속도 배율.
const REFLECTOR_HALF_THICK := 4.0
const REFLECTOR_DAMP := 0.9
## 가속 반사판(T136a, 강화판): 튕긴 뒤 속도 × REFLECTOR_BOOST(원본 REFLECTOR_DAMP 대신), 그 뒤 우주선 max_speed로 자름.
## 능력 무효면 원본(× REFLECTOR_DAMP). 시뮬 sim34 상단과 같아야 한다.
const REFLECTOR_BOOST := 1.2
## 초가속 반사판(T161b, 150 초강화판): ReflectorBoost.hyper — 튕긴 뒤 × REFLECTOR_HYPER, 판 길이 × REFLECTOR_HYPER_LEN. 무효면 원본 반사판.
const REFLECTOR_HYPER := 1.4
const REFLECTOR_HYPER_LEN := 1.25
## 충전 정거장: 판정 반경(우주선 Reach와 더함), 채우는 양 = 지급량 × 비율(상한 지급량), 한 판 한 번.
const CHARGER_RADIUS := 20.0
const CHARGER_RATIO := 0.3
## 은하수 길(T64, 단원 7): 입구 원 반경(탑승 = 우주선 중심 거리 < 이 값 + Reach), 조절점 한 칸을 나누는 수(Catmull-Rom).
## 시뮬 tools/stage_sim/sim15.py 상단과 같아야 한다.
const MILKY_GATE_RADIUS := 20.0
const MILKY_SUBDIV := 16

## 능력 행성(T30, 단원 3). 중력·충돌은 행성 등급 그대로, 능력은 이 표 한 곳. 영역 반경 = 등급 몸체 반경 + 여유.
## 판정은 우주선 중심 기준(링이 그려진 곳 = 판정이 바뀌는 곳). 시뮬 tools/stage_sim/sim12.py 상단과 같아야 한다.
## 얼음: 서리 영역 안이면 매 프레임 속도 × (1 − ICE_DRAG·DT). 여러 얼음 행성이 겹쳐도 프레임당 한 번.
const FROST_MARGIN := 60.0
const ICE_DRAG := 0.6
## 화염: 열 영역 안이면 열 += HEAT_RATE·DT, 밖이면 −= HEAT_COOL·DT(0~1, 스테이지에 게이지 하나). 1이면 HEAT 실패.
## 안에 계속 있으면 1/0.6 ≈ 1.67초에 터진다. 다 식는 데 3.3초.
const HEAT_MARGIN := 80.0
const HEAT_RATE := 0.6
const HEAT_COOL := 0.3
## 강화판 A(T136a): 용암 = 화염 + strong, 액체질소 = 얼음 + strong. 영역 반경 = 원본 반경 × STRONG_ZONE,
## 열 오름 = HEAT_RATE × LAVA_HEAT(식힘 같음), 감속 = ICE_DRAG × LN2_DRAG. 겹치면 센 값 하나(프레임당 한 번).
## 능력 무효면 능력 꺼짐(원본에 무효를 쓴 것과 같음 (INBOX 2026-12-22 09:20)). 시뮬 sim34 상단과 같아야 한다.
const STRONG_ZONE := 1.3
const LAVA_HEAT := 1.7  # 사람 2026-12-30: 2.0 → 1.7(가득 차기 0.83 → 0.98초)
const LN2_DRAG := 2.0
## 자기장(T42, 단원 4): 영역(몸체 + MAG_MARGIN) 안이면 매 프레임 속도를 spin × MAG_TURN × DT 라디안 돌린다
## (속력 그대로, spin 1 = 화면에서 시계, −1 = 반시계). 여러 영역이 겹치면 각을 더한다.
const MAG_MARGIN := 90.0
const MAG_TURN := 1.2

## 단원 6(T58). 시뮬 tools/stage_sim/sim14.py 상단과 같아야 한다.
## 태양: 새 등급 한 줄. Large(3750) < 최대 가속 4440 < 블랙홀(11250). 링 = 남보라(Large와 블랙홀 사이).
const SUN := {"body": 80.0, "radius": 340.0, "strength": 16_000_000.0, "min_dist": 60.0,
	"color": Color(0.62, 0.43, 1.0, 0.95), "width": 3.0}
## 코로나(닿으면 CORONA): 반경 = 몸체 + CALM, 플레어 때 몸체 + FLARE. 플레어 시작·끝 FLARE_RAMP 프레임 동안 부풀고 가라앉는다.
## 판정 = 선체 캡슐 축과 태양 중심 거리 < 코로나 반경(선체 반지름만큼 파고들어야 실패). 코로나가 몸체를 늘 덮어 몸체 충돌은 따로 없다.
const CORONA_CALM := 20.0
const CORONA_FLARE := 70.0
const FLARE_RAMP := 12
## 강화판 B(T136b, 단원 21~). 능력 무효: 밀리초 펄서·청색 거성 = 원본 수치, 태양풍 = 바람 없음 (INBOX 2026-12-22 09:20). 시뮬 sim35 상단과 같아야 한다.
## 밀리초 펄서: 켜짐·꺼짐 프레임 = 원본 프레임 ÷ MS_PULSAR_DIV(반올림), 위상 프레임 그대로. 세기·영향권 같음.
const MS_PULSAR_DIV := 2.0
## 태양풍 폭풍: 띠 가속 × SOLAR_WIND.
const SOLAR_WIND := 2.0
## T161f 강착류 띠(초강화판): 띠 가속 × ACCRETION_WIND, 붕괴 블랙홀 쪽으로 휜 호 띠. 시뮬 sim44 ACCRETION_WIND.
const ACCRETION_WIND := 3.0
## 청색 거성: 몸체·영향권·코로나 여유 × GIANT_SCALE, 세기 1,750만, 플레어 켜짐 프레임 × GIANT_FLARE(주기 그대로).
## 능력 무효 = 태양 수치(SUN 세기·영향권, CORONA_CALM·FLARE, 플레어 원본 길이) — 몸체 크기는 그대로.
const GIANT_SCALE := 1.4
const GIANT_FLARE := 1.5
const BLUE_GIANT := {"body": 112.0, "radius": 476.0, "strength": 17_500_000.0, "min_dist": 60.0,
	"color": Color(0.58, 0.5, 1.0, 0.95), "width": 3.0}
## 강화판 C(T141a, 단원 22~). 능력 무효: 혜성·초대질량 = 원본 수준, 암흑 성운 = 숨김 없음 (INBOX 2026-12-22 09:20). 시뮬 sim36 상단과 같아야 한다.
## 혜성: 소행성 + 꼬리(중심에서 진행 반대 방향 선분, 우주선 중심 거리 < 반폭이면 COMET).
const COMET_TAIL_LEN := 140.0
const COMET_TAIL_HALF := 10.0
## T161e 빨려 드는 혜성(초강화판): 꼬리 × 1.5, 몸 반지름(r − 몸 ≤ 붕괴 지평선이면 그 주기 삼킴). 시뮬 sim44 COMET_HYPER_TAIL·COMET_BODY.
const COMET_HYPER_TAIL := 1.5
const COMET_HYPER_BODY := 14.0
## T161i 조석 거성(초강화판): 코로나 = 원 + 붕괴 블랙홀 쪽 끝점(중심에서 R × (TIP0 + TIP1 × min(k, 1)))의 볼록 껍질. 시뮬 sim44 TIDAL_TIP0·1.
const TIDAL_TIP0 := 1.5
const TIDAL_TIP1 := 0.5
## 초대질량 블랙홀: 코어 그대로, 영향권 × 1.3, 세기 × 1.5 + 강착원반 고리(반경·띠 반폭·마주 본 틈 2개 각도·한 바퀴 프레임).
## 고리 반경 180: 2,700만에서 원궤도 속력 410이 되는 r ≈ 160 밖(안쪽 고리는 틈을 지나도 상한 때문에 코어로 빨려 들어 판단이 안 됨).
const SMBH := {"body": 24.0, "radius": 390.0, "strength": 27_000_000.0, "min_dist": 40.0,
	"color": Color(0.55, 0.12, 0.85, 0.92), "width": 3.0}
const DISK_RADIUS := 180.0
const DISK_HALF_W := 6.0
const DISK_GAP_DEG := 60.0
const DISK_PERIOD := 360
## 붕괴 블랙홀(T161a, 150 중심 초강화판 — 초대질량의 초강화판). 나이 u → k = u / 제한 프레임, 지평선·영향권·세기를 k로 선형(아래 시작값 → 끝값).
## 피날레 전 k ≤ 1, 진입 다음 프레임부터 u = finale_u + (frame − 진입), k ≤ grow_max. 스테이지 export가 바꿈. 시뮬 sim44 상단과 같아야 한다.
const COLLAPSE := {"body0": 24.0, "body1": 150.0, "radius0": 390.0, "radius1": 1100.0, "strength0": 27_000_000.0, "strength1": 90_000_000.0,
	"min_dist": 40.0, "limit_seconds": 60.0, "grow_max": 1.6}
## 삼켜지는 그림 길이(프레임, 그림만 — 물리는 닿은 프레임에 바로 꺼짐).
const COLLAPSE_SWALLOW_F := 20
## 붕괴·150 초강화판 테마색(설계 문서 끝 절, 목업 A ACC).
const COLLAPSE_ACC := Color(1.0, 0.647, 0.314)
## 암흑 성운: 숨김 반경 × NEBULA_SCALE, 시작점 ↔ 끝점 왕복 NEBULA_SPEED px/s.
const NEBULA_SCALE := 1.6
const NEBULA_SPEED := 12.0
## 강화판 D(T141b, 단원 23~). 능력 무효: 반복 FRB·캐링턴 = 꺼짐, 허리케인 = 원본 폭풍 (INBOX 2026-12-22 09:20). 시뮬 sim37 상단과 같아야 한다.
## 반복 FRB: 원본 박자마다 파면 FRB_REPEAT 겹, 겹 i는 FRB_REPEAT_GAP × i 프레임 늦게(세기·속도 같음, 겹마다 한 번 밂).
const FRB_REPEAT := 3
const FRB_REPEAT_GAP := 30
## 캐링턴 폭풍: 반주기 프레임 ÷ CARRINGTON_DIV(반올림, 위상 그대로), 도는 세기 × CARRINGTON_TURN.
const CARRINGTON_DIV := 2.0
const CARRINGTON_TURN := 1.5
## 플라즈마 허리케인: 위험 반경 × HURR_SCALE, 바깥 회전 고리 = 중심 거리 < radius × HURR_RING이면 spin × HURR_MULT × MAG_TURN 회전.
const HURR_SCALE := 1.3
const HURR_RING := 2.2
const HURR_MULT := 2.0
## 붉은 요정: 영역 = 행성 중심에서 (몸체 + SPRITE_MARGIN) 이상 영향권 미만, fan_dir_deg ± SPRITE_HALF_ANGLE 부채꼴.
## 안이면 연료 += SPRITE_FUEL·DT(초/초, 상한 = 탱크), 열 += HEAT_RATE × SPRITE_HEAT·DT(화염과 같은 게이지, 화염 영역이면 화염 값).
const SPRITE_MARGIN := 30.0
const SPRITE_HALF_ANGLE := 40.0
const SPRITE_FUEL := 0.25
const SPRITE_HEAT := 0.8

## 단원 8 바람(T74). 시뮬 tools/stage_sim/sim17.py 상단과 같아야 한다.
## 영역 안이면 고정 가속(px/s², 연료 안 씀)을 중력처럼 적분 전에 더한다(속도 상한 그대로).
## 직선 띠(WindBelt) = 노드 로컬 +x 방향. 원형(AbilityPlanet WIND) = 몸체 + WIND_MARGIN ≤ d < 영향권 × WIND_OUTER, 접선 × spin.
const WIND_ACCEL := 120.0
const WIND_MARGIN := 30.0
const WIND_OUTER := 0.7

## 전파 돌풍 행성(T76a, AbilityPlanet FRB). 시뮬 tools/stage_sim/sim18.py 상단과 같아야 한다.
## FRB_PERIOD_F 프레임마다 몸체에서 파면이 FRB_STEP px/프레임으로 퍼지고 영향권에서 사라진다.
## 파면이 우주선을 지나는 프레임에 바깥쪽으로 FRB_PUSH px/s를 한 번 더한다(파면 하나에 한 번). 예고 = 터지기 FRB_WARN_F 프레임 전부터.
const FRB_PERIOD_F := 180
const FRB_STEP := 4.0
const FRB_PUSH := 120.0
const FRB_WARN_F := 60
## 번개 제트 행성 셋(T80, AbilityPlanet BLUE/GIANT/TGF). 시뮬 tools/stage_sim/sim19.py 상단과 같아야 한다.
## 빔 = 행성 중심에서 jet_dir_deg 방향, 축 거리 몸체 ≤ along < 끝, |옆| < JET_HALF_W(우주선 중심 판정).
## 주기 JET_PERIOD_F 프레임, 위상 jet_phase(초). 예고 = JET_WARN_F 프레임 전부터.
const JET_HALF_W := 20.0
const JET_PERIOD_F := 240
const JET_WARN_F := 60
## 블루: 끝 = 영향권 × BLUE_REACH, 빔 안이면 빔 방향 BLUE_ACCEL px/s²(바람 자리, 연료 안 씀).
const BLUE_ACCEL := 300.0
const BLUE_REACH := 0.6
## 자이언트: 끝 = 영향권, 주기 앞 GIANT_ON_F 프레임 켜짐. 켜진 빔 안 = 실패 JET(보호막이 막음).
const GIANT_ON_F := 90
## TGF: 영역 = 중심 거리 < 몸체 + TGF_MARGIN. 주기 앞 TGF_FLASH_F 프레임 섬광. 섬광 때 영역 안이면 TGF_LOCK_F 프레임 추진 잠김.
const TGF_MARGIN := 90.0
const TGF_FLASH_F := 12
const TGF_LOCK_F := 60
## 강화판 E(T145a, 단원 24~): AbilityPlanet BLUE/GIANT/TGF + strong. 능력 무효면 꺼짐 (INBOX 2026-12-22 09:20). 시뮬 sim38 상단과 같아야 한다.
## 강화 블루: 반폭·끝 배율·가속. 초거대 제트: 반폭·끝 = 영향권 × 배율·예고 프레임(그림만, 켜짐·주기 그대로).
## 강화 TGF: 영역 = 몸체 + 여유, 잠김 프레임(잠김은 max로 합침 — 긴 잠김을 짧은 섬광이 줄이지 않음).
const BLUE_STRONG_HALF_W := 26.0
const BLUE_STRONG_REACH := 0.9
const BLUE_STRONG_ACCEL := 450.0
const SUPER_JET_HALF_W := 32.0
const SUPER_JET_REACH := 1.3
const SUPER_JET_WARN_F := 30
const TGF_STRONG_MARGIN := 135.0
const TGF_STRONG_LOCK_F := 120
## 강화판 F(T145b, 단원 25~): AbilityPlanet SPRITE/MAGNETAR/MAG + strong. 능력 무효면 꺼짐 (INBOX 2026-12-22 09:20). 시뮬 sim39 상단과 같아야 한다.
## 거대 요정: 부채꼴 반각·열 배율(급유 그대로, 겹치면 센 값 하나).
## 거대 플레어 마그네타: SGR 차례 c(나이의 몫)가 posmod(c, 3) == 2면 작은 링 대신 거대 링 — 퍼지는 속도·반폭·끝 = 영향권 × 배율,
##   예고 FLARE_WARN_F(그림만). 닿으면 실패 FLARE(보호막이 막음).
## 자기꼬리 행성: 영역 = 원(몸체 + MAG_MARGIN = R) + 꼬리(tail_dir_deg, 끝 = 중심에서 R + MAGTAIL_LEN, 끝 반폭 MAGTAIL_END).
##   판정 = 가늘어지는 캡슐(AbilityPlanet.in_zone). 회전 = spin × MAGTAIL_TURN × MAG_TURN.
const GIANT_SPRITE_HALF_ANGLE := 60.0
const GIANT_SPRITE_HEAT := 2.0
## 검은 요정(T161g, 150 초강화판): SPRITE + strong + hyper — 반각은 거대 요정 그대로, 급유 × BLACK_SPRITE_FUEL, 열 = 원본 × BLACK_SPRITE_HEAT(거대 요정 × 2 대신). 시뮬 sim44.
const BLACK_SPRITE_FUEL := 4.0
const BLACK_SPRITE_HEAT := 5.0
const FLARE_EVERY := 3
const FLARE_STEP := 10.0
const FLARE_HALF_W := 16.0
const FLARE_REACH := 1.6
const FLARE_WARN_F := 90
## 붕괴 마그네타(T161b, 150 초강화판): MAGNETAR + strong + hyper — 거대 링이 2번에 1번, 퍼지는 속도 × 1.3, 예고 × 2/3. 반폭·끝 그대로.
const FLARE_HYPER_EVERY := 2
const FLARE_HYPER_STEP := 13.0
const FLARE_HYPER_WARN_F := 60
const MAGTAIL_LEN := 260.0
const MAGTAIL_END := 30.0
const MAGTAIL_TURN := 1.25

## 마그네타(T91, AbilityPlanet MAGNETAR). 시뮬 tools/stage_sim/sim20.py 상단과 같아야 한다. 중력·몸체는 행성 등급 그대로.
## 자기장: 중심 거리 < 몸체 + MGR_MARGIN이면 속도를 spin × MGR_TURN × DT 돌린다(자기장 행성과 같은 자리, 각을 더함).
## SGR 링: SGR_PERIOD_F 프레임마다 몸체에서 SGR_STEP px/프레임으로 퍼져 영향권에서 사라짐. 우주선 중심이 링 선에서
## SGR_HALF_W 안이거나 한 프레임 사이에 링이 우주선을 넘어가면 실패 SGR(보호막이 막음). 예고 = 터지기 SGR_WARN_F 프레임 전부터.
const MGR_MARGIN := 60.0
const MGR_TURN := 3.5
const SGR_PERIOD_F := 300
const SGR_STEP := 5.0
const SGR_HALF_W := 8.0
const SGR_WARN_F := 60

## 적 포대(T110a, Turret.gd: 레이저·추진 봉인탄). 시뮬 tools/stage_sim/sim28.py 상단과 같아야 한다. 중력 없음.
## 나이 g = posmod(frame + round(phase·60), period). 몸체 = 선체 캡슐 축 거리 < TURRET_BODY × HITBOX_SCALE + 선체 반지름 → HAZARD.
## 레이저: g < LASER_WARN_F 예고, LASER_WARN_F ≤ g < + LASER_ON_F 발사. 빔 = 축 거리 TURRET_BODY ≤ along < reach, |옆| < LASER_HALF_W(우주선 중심) → LASER.
## 봉인탄: g = SHELL_WARN_F에 발사, SHELL_SPEED로 곧게, 포대 중심에서 거리 ≤ reach 동안 산다. 프레임 시작 위치와 중심 거리 < SHELL_HIT면
## 추진 SEAL_LOCK_F 프레임 잠김(TGF 잠김과 같은 변수·그림).
const TURRET_BODY := 18.0
const TURRET_PERIOD_F := 240
const LASER_WARN_F := 60
const LASER_ON_F := 30
const LASER_HALF_W := 10.0
const SHELL_WARN_F := 30
const SHELL_SPEED := 260.0
const SHELL_HIT := 14.0
const SEAL_LOCK_F := 60
## T110b 빙결탄(kind FREEZE): 봉인탄과 같은 탄(예고·속도·맞음), 맞으면 우주선이 FREEZE_F 프레임 그 자리에 멈춤(이동 단계 전체를 건너뜀, 세계는 돎).
## 아군 급유선(kind TANKER): 주기 TANKER_PERIOD_F, 예고 SHELL_WARN_F 뒤 캡슐을 CAPSULE_SPEED로, 프레임 시작 위치와 중심 거리 < CAPSULE_HIT면
## 연료 += 지급량 × CAPSULE_RATIO(상한 지급량). 몸체 충돌 없음·아이템 대상 아님. 시뮬 sim29 상단과 같아야 한다.
const FREEZE_F := 30
const TANKER_PERIOD_F := 300
const CAPSULE_SPEED := 180.0
const CAPSULE_HIT := 24.0
const CAPSULE_RATIO := 0.25
## T118a 중력건(kind GRAVGUN): 봉인탄과 같은 탄(우주선에 무해), 사거리 끝(행성 표면)에서 사라진 나이부터 GUN_F 프레임 동안
## 목표 행성 중력 × GUN_UP(빨강) 또는 GUN_DOWN(파랑). 아이템 배율과 곱. period ≥ GUN_F. 시뮬 sim30.
const GUN_F := 180
const GUN_UP := 1.5
const GUN_DOWN := 0.5
## T118b 기믹 설치탄(kind DEPLOY): 봉인탄과 같은 탄(우주선에 무해), 사거리 끝(착탄 점)에서 사라진 나이부터 DEPLOY_F 프레임 동안
## 자식 Payload(바람 띠·자기장 영역·플라즈마 폭풍)가 켜진다. period ≥ DEPLOY_F. 시뮬 sim31.
const DEPLOY_F := 240
## 강화판 H(T151a, 단원 26~): Turret LASER/GRAVGUN/FREEZE + strong. 능력 무효면 침묵 (INBOX 2026-12-22 09:20). 시뮬 sim41 상단과 같아야 한다.
## 연사 포대: 예고 뒤 RAPID_ON_F 켜짐 × RAPID_SHOTS, 사이 RAPID_GAP_F 꺼짐(반폭·주기 = 레이저).
## 역중력건: 목표 행성 중력 × GUN_REVERSE(GUN_F 동안, 아이템 배율과 곱). 능력 무효 = × GUN_DOWN.
## 극저온탄: 멈춤 CRYO_FREEZE_F + 맞은 자리에 서리 영역(반지름 CRYO_FROST_R, 맞은 프레임부터 CRYO_FROST_F, 감속 ICE_DRAG — 얼음과 겹치면 센 값 하나).
const RAPID_ON_F := 20
const RAPID_GAP_F := 20
const RAPID_SHOTS := 3
const GUN_REVERSE := -0.8
const CRYO_FREEZE_F := 45
const CRYO_FROST_R := 80.0
const CRYO_FROST_F := 180
## 강화판 I(T151b): Turret SHELL/DEPLOY + strong. 시뮬 sim42 상단과 같아야 한다.
## 확산 봉인탄: 직접 맞지 않은 탄이 사거리 끝(착탄 나이 = gun_hit_age)부터 BURST_F 동안 터짐, 프레임 시작 위치가 BURST_R 안이면 잠김 BURST_LOCK_F
## (직접 맞아도 같음, 탄 하나에 한 번, 잠김은 긴 쪽이 남음). period ≥ 착탄 나이 + BURST_F. 능력 무효 = 침묵 (INBOX 2026-12-22 09:20).
## 강화 설치탄: 설치물이 태양풍 띠(SOLAR_WIND)·자기꼬리 영역(MAGTAIL_*)·허리케인(HURR_*). 능력 무효 = 침묵(설치 없음). 새 수치 없음.
const BURST_R := 90.0
const BURST_F := 12
const BURST_LOCK_F := 90
## T118a 구조 캡슐: RESCUE_DRIFT px/s로 곧게 표류(중력 아님), drift_len을 다 가면 잃음. 프레임 시작 위치와 중심 거리 < RESCUE_HIT면 끌기 시작,
## 끄는 동안 추진 가속 × RESCUE_THRUST, 그림은 우주선 뒤 RESCUE_TOW px.
const RESCUE_DRIFT := 12.0
const RESCUE_HIT := 22.0
const RESCUE_THRUST := 0.75
const RESCUE_TOW := 48.0

## 피날레 구간(T85, 보이기 전용 자동 비행 — 시뮬에 없음). 진입 = 우주선 중심 거리 < FinaleZone.radius.
## 진입 속력에서 FINALE_SPEED까지 FINALE_ACCEL로 올리며 경로를 따라 Goal로, 도착 뒤 FINALE_HOLD 프레임 섬광 → 결과 패널.
const FINALE_SPEED := 720.0
const FINALE_ACCEL := 900.0
const FINALE_MIN_SPEED := 160.0
const FINALE_HOLD := 50
const FINALE_SUBDIV := 16


static func hitbox(body_radius: float) -> float:
	return body_radius * HITBOX_SCALE


static func planet(size: int) -> Dictionary:
	return PLANET[size]


static func moon(size: int) -> Dictionary:
	return MOON[size]


## 중력장 링(GravityViz)에 등급 값을 넣는다.
static func apply_viz(viz: Node, spec: Dictionary) -> void:
	if viz == null:
		return
	viz.set("radius", spec["radius"])
	viz.set("dash_color", spec["color"])
	# 테서랙트 오렌지 요소(StageBase._orange_fields)가 표시한 링은 다시 그려도 주황 유지(알파만 등급).
	if viz.has_meta("tess_field"):
		viz.set("dash_color", Color(viz.get_meta("tess_field"), (spec["color"] as Color).a))
	viz.set("width", spec["width"])
	if viz is CanvasItem:
		(viz as CanvasItem).queue_redraw()
