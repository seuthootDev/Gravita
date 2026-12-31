extends Node

## 전역 진행 상태와 씬 전환. 오토로드 이름: GameState.
## 모든 씬 전환은 여기를 거친다(loop/checks.sh C7).

const SAVE_PATH := "user://progress.cfg"
const MENU_SCENE := "res://scenes/startScreen/StartScreen.tscn"
const SELECT_SCENE := "res://scenes/ui/StageSelect.tscn"
const CREDITS_SCENE := "res://scenes/ui/Credits.tscn"  # TC: 150 클리어 → 엔딩 크레딧 → 메뉴(옛 ui/Ending을 대신함)
const RESCUE_BOOK_SCENE := "res://scenes/ui/RescueBook.tscn"
const SETTINGS_SCENE := "res://scenes/ui/Settings.tscn"
const LICENSES_SCENE := "res://scenes/ui/Licenses.tscn"  # TCc: 메뉴 "크레딧/라이선스"
const Rescues := preload("res://scenes/core/Rescues.gd")
const Zodiac := preload("res://scenes/core/Zodiac.gd")
const Skins := preload("res://scenes/core/Skins.gd")
const ZODIAC_BOOK_SCENE := "res://scenes/ui/ZodiacBook.tscn"
const SHIP_DRESS_SCENE := "res://scenes/ui/ShipDress.tscn"

## 스테이지 선택 화면의 칸 수와 칸 이름. 칸 i의 id는 slot_id(i) = "stage<i+1>".
## STAGES에 아직 없는 칸은 선택 화면에서 "준비 중"으로 보인다. 마지막 칸(stage150)을 클리어하면 엔딩(T160).
## 칸 이름 = 번역 키(`assets/i18n/strings.csv`, 보여 줄 때 tr() — ARCHITECTURE "번역").
const SLOT_COUNT := 150
const SLOT_NAMES: Array[String] = ["S001_NAME", "S002_NAME", "S003_NAME", "S004_NAME", "S005_NAME", "S006_NAME", "S007_NAME", "S008_NAME", "S009_NAME", "S010_NAME",
	"S011_NAME", "S012_NAME", "S013_NAME", "S014_NAME", "S015_NAME", "S016_NAME", "S017_NAME", "S018_NAME", "S019_NAME", "S020_NAME",
	"S021_NAME", "S022_NAME", "S023_NAME", "S024_NAME", "S025_NAME", "S026_NAME", "S027_NAME", "S028_NAME", "S029_NAME", "S030_NAME",
	"S031_NAME", "S032_NAME", "S033_NAME", "S034_NAME", "S035_NAME", "S036_NAME", "S037_NAME", "S038_NAME", "S039_NAME", "S040_NAME",
	"S041_NAME", "S042_NAME", "S043_NAME", "S044_NAME", "S045_NAME", "S046_NAME", "S047_NAME", "S048_NAME", "S049_NAME", "S050_NAME",
	"S051_NAME", "S052_NAME", "S053_NAME", "S054_NAME", "S055_NAME", "S056_NAME", "S057_NAME", "S058_NAME", "S059_NAME", "S060_NAME",
	"S061_NAME", "S062_NAME", "S063_NAME", "S064_NAME", "S065_NAME", "S066_NAME", "S067_NAME", "S068_NAME", "S069_NAME", "S070_NAME",
	"S071_NAME", "S072_NAME", "S073_NAME", "S074_NAME", "S075_NAME", "S076_NAME", "S077_NAME", "S078_NAME", "S079_NAME", "S080_NAME",
	"S081_NAME", "S082_NAME", "S083_NAME", "S084_NAME", "S085_NAME", "S086_NAME", "S087_NAME", "S088_NAME", "S089_NAME", "S090_NAME",
	"S091_NAME", "S092_NAME", "S093_NAME", "S094_NAME", "S095_NAME", "S096_NAME", "S097_NAME", "S098_NAME", "S099_NAME", "S100_NAME",
	"S101_NAME", "S102_NAME", "S103_NAME", "S104_NAME", "S105_NAME", "S106_NAME", "S107_NAME", "S108_NAME", "S109_NAME", "S110_NAME",
	"S111_NAME", "S112_NAME", "S113_NAME", "S114_NAME", "S115_NAME", "S116_NAME", "S117_NAME", "S118_NAME", "S119_NAME", "S120_NAME",
	"S121_NAME", "S122_NAME", "S123_NAME", "S124_NAME", "S125_NAME", "S126_NAME", "S127_NAME", "S128_NAME", "S129_NAME", "S130_NAME",
	"S131_NAME", "S132_NAME", "S133_NAME", "S134_NAME", "S135_NAME", "S136_NAME", "S137_NAME", "S138_NAME", "S139_NAME", "S140_NAME",
	"S141_NAME", "S142_NAME", "S143_NAME", "S144_NAME", "S145_NAME", "S146_NAME", "S147_NAME", "S148_NAME", "S149_NAME", "S150_NAME"]
## 단원: 칸 번호(1부터) 범위. 선택 화면 페이지 제목에 쓴다. 단원 끝 칸의 첫 클리어 보상은 UNIT_REWARDS.
const UNITS: Array[Dictionary] = [
	{"unit": 1, "first": 1, "last": 10},
	{"unit": 2, "first": 11, "last": 15},
	{"unit": 3, "first": 16, "last": 20},
	{"unit": 4, "first": 21, "last": 25},
	{"unit": 5, "first": 26, "last": 30},
	{"unit": 6, "first": 31, "last": 35},
	{"unit": 7, "first": 36, "last": 40},
	{"unit": 8, "first": 41, "last": 45},
	{"unit": 9, "first": 46, "last": 50},
	{"unit": 10, "first": 51, "last": 55},
	{"unit": 11, "first": 56, "last": 60},
	{"unit": 12, "first": 61, "last": 65},
	{"unit": 13, "first": 66, "last": 70},
	{"unit": 14, "first": 71, "last": 75},
	{"unit": 15, "first": 76, "last": 80},
	{"unit": 16, "first": 81, "last": 85},
	{"unit": 17, "first": 86, "last": 90},
	{"unit": 18, "first": 91, "last": 95},
	{"unit": 19, "first": 96, "last": 100},
	{"unit": 20, "first": 101, "last": 105},
	{"unit": 21, "first": 106, "last": 110},
	{"unit": 22, "first": 111, "last": 115},
	{"unit": 23, "first": 116, "last": 120},
	{"unit": 24, "first": 121, "last": 125},
	{"unit": 25, "first": 126, "last": 130},
	{"unit": 26, "first": 131, "last": 135},
	{"unit": 27, "first": 136, "last": 140},
	{"unit": 28, "first": 141, "last": 145},
	{"unit": 29, "first": 146, "last": 150},
]

## 은하(T105): 은하마다 칸 범위·단원·테마. 저장 섹션은 은하마다 따로("<id>/stage1"). 지금은 우리은하 하나 = 칸 1~SLOT_COUNT 전부.
## 다음 은하를 넣을 때 그 은하의 STAGES·SLOT_NAMES·UNITS 묶음을 여기 항목에 단다(지금 표들은 우리은하 몫).
const DEFAULT_GALAXY := "milkyway"
const GALAXIES: Array[Dictionary] = [
	{"id": "milkyway", "name": "Milky Way", "first": 1, "last": SLOT_COUNT, "theme": "milkyway"},
]
const GalaxyTheme := preload("res://scenes/core/GalaxyTheme.gd")
const SKY_MATERIAL := "res://materials/starfield_bg.tres"

## 스테이지 목록. 순서 = 해금 순서. T4~T8에서 항목을 추가한다.
## icon = 선택 화면 자전 아이콘 종류(SpinPlanet.KINDS, 그 판의 핵심 천체 — UI 개편 2026-12-08).
const STAGES: Array[Dictionary] = [
	{"id": "stage1", "icon": "rocky", "name": "S001_NAME", "path": "res://scenes/stages/stage1/Stage1.tscn"},
	{"id": "stage2", "icon": "gas", "name": "S002_NAME", "path": "res://scenes/stages/stage2/Stage2.tscn"},
	{"id": "stage3", "icon": "ice", "name": "S003_NAME", "path": "res://scenes/stages/stage3/Stage3.tscn"},
	{"id": "stage4", "icon": "blackhole", "name": "S004_NAME", "path": "res://scenes/stages/stage4/Stage4.tscn"},
	{"id": "stage5", "icon": "volcanic", "name": "S005_NAME", "path": "res://scenes/stages/stage5/Stage5.tscn"},
	{"id": "stage6", "icon": "gas", "name": "S006_NAME", "path": "res://scenes/stages/stage6/Stage6.tscn"},
	{"id": "stage7", "icon": "rocky", "name": "S007_NAME", "path": "res://scenes/stages/stage7/Stage7.tscn"},
	{"id": "stage8", "icon": "toxic", "name": "S008_NAME", "path": "res://scenes/stages/stage8/Stage8.tscn"},
	{"id": "stage9", "icon": "ice", "name": "S009_NAME", "path": "res://scenes/stages/stage9/Stage9.tscn"},
	{"id": "stage10", "icon": "blackhole", "name": "S010_NAME", "path": "res://scenes/stages/stage10/Stage10.tscn"},
	{"id": "stage11", "icon": "pulsar", "name": "S011_NAME", "path": "res://scenes/stages/stage11/Stage11.tscn"},
	{"id": "stage12", "icon": "rocky", "name": "S012_NAME", "path": "res://scenes/stages/stage12/Stage12.tscn"},
	{"id": "stage13", "icon": "ringed", "name": "S013_NAME", "path": "res://scenes/stages/stage13/Stage13.tscn"},
	{"id": "stage14", "icon": "pulsar", "name": "S014_NAME", "path": "res://scenes/stages/stage14/Stage14.tscn"},
	{"id": "stage15", "icon": "gas", "name": "S015_NAME", "path": "res://scenes/stages/stage15/Stage15.tscn"},
	{"id": "stage16", "icon": "frost", "name": "S016_NAME", "path": "res://scenes/stages/stage16/Stage16.tscn"},
	{"id": "stage17", "icon": "blaze", "name": "S017_NAME", "path": "res://scenes/stages/stage17/Stage17.tscn"},
	{"id": "stage18", "icon": "blaze", "name": "S018_NAME", "path": "res://scenes/stages/stage18/Stage18.tscn"},
	{"id": "stage19", "icon": "frost", "name": "S019_NAME", "path": "res://scenes/stages/stage19/Stage19.tscn"},
	{"id": "stage20", "icon": "frost", "name": "S020_NAME", "path": "res://scenes/stages/stage20/Stage20.tscn"},
	{"id": "stage21", "icon": "magnet", "name": "S021_NAME", "path": "res://scenes/stages/stage21/Stage21.tscn"},
	{"id": "stage22", "icon": "magnet", "name": "S022_NAME", "path": "res://scenes/stages/stage22/Stage22.tscn"},
	{"id": "stage23", "icon": "cloud", "name": "S023_NAME", "path": "res://scenes/stages/stage23/Stage23.tscn"},
	{"id": "stage24", "icon": "magnet", "name": "S024_NAME", "path": "res://scenes/stages/stage24/Stage24.tscn"},
	{"id": "stage25", "icon": "cloud", "name": "S025_NAME", "path": "res://scenes/stages/stage25/Stage25.tscn"},
	{"id": "stage26", "icon": "magnet", "name": "S026_NAME", "path": "res://scenes/stages/stage26/Stage26.tscn"},
	{"id": "stage27", "icon": "blaze", "name": "S027_NAME", "path": "res://scenes/stages/stage27/Stage27.tscn"},
	{"id": "stage28", "icon": "toxic", "name": "S028_NAME", "path": "res://scenes/stages/stage28/Stage28.tscn"},
	{"id": "stage29", "icon": "blackhole", "name": "S029_NAME", "path": "res://scenes/stages/stage29/Stage29.tscn"},
	{"id": "stage30", "icon": "magnet", "name": "S030_NAME", "path": "res://scenes/stages/stage30/Stage30.tscn"},
	{"id": "stage31", "icon": "sun", "name": "S031_NAME", "path": "res://scenes/stages/stage31/Stage31.tscn"},
	{"id": "stage32", "icon": "sprite", "name": "S032_NAME", "path": "res://scenes/stages/stage32/Stage32.tscn"},
	{"id": "stage33", "icon": "sun", "name": "S033_NAME", "path": "res://scenes/stages/stage33/Stage33.tscn"},
	{"id": "stage34", "icon": "sprite", "name": "S034_NAME", "path": "res://scenes/stages/stage34/Stage34.tscn"},
	{"id": "stage35", "icon": "sun", "name": "S035_NAME", "path": "res://scenes/stages/stage35/Stage35.tscn"},
	{"id": "stage36", "icon": "ringed", "name": "S036_NAME", "path": "res://scenes/stages/stage36/Stage36.tscn"},
	{"id": "stage37", "icon": "toxic", "name": "S037_NAME", "path": "res://scenes/stages/stage37/Stage37.tscn"},
	{"id": "stage38", "icon": "ice", "name": "S038_NAME", "path": "res://scenes/stages/stage38/Stage38.tscn"},
	{"id": "stage39", "icon": "blackhole", "name": "S039_NAME", "path": "res://scenes/stages/stage39/Stage39.tscn"},
	{"id": "stage40", "icon": "volcanic", "name": "S040_NAME", "path": "res://scenes/stages/stage40/Stage40.tscn"},
	{"id": "stage41", "icon": "gas", "name": "S041_NAME", "path": "res://scenes/stages/stage41/Stage41.tscn"},
	{"id": "stage42", "icon": "frb", "name": "S042_NAME", "path": "res://scenes/stages/stage42/Stage42.tscn"},
	{"id": "stage43", "icon": "rocky", "name": "S043_NAME", "path": "res://scenes/stages/stage43/Stage43.tscn"},
	{"id": "stage44", "icon": "frb", "name": "S044_NAME", "path": "res://scenes/stages/stage44/Stage44.tscn"},
	{"id": "stage45", "icon": "frb", "name": "S045_NAME", "path": "res://scenes/stages/stage45/Stage45.tscn"},
	{"id": "stage46", "icon": "jet_blue", "name": "S046_NAME", "path": "res://scenes/stages/stage46/Stage46.tscn"},
	{"id": "stage47", "icon": "jet_giant", "name": "S047_NAME", "path": "res://scenes/stages/stage47/Stage47.tscn"},
	{"id": "stage48", "icon": "jet_tgf", "name": "S048_NAME", "path": "res://scenes/stages/stage48/Stage48.tscn"},
	{"id": "stage49", "icon": "jet_giant", "name": "S049_NAME", "path": "res://scenes/stages/stage49/Stage49.tscn"},
	{"id": "stage50", "icon": "jet_tgf", "name": "S050_NAME", "path": "res://scenes/stages/stage50/Stage50.tscn"},
	{"id": "stage51", "icon": "magnetar", "name": "S051_NAME", "path": "res://scenes/stages/stage51/Stage51.tscn"},
	{"id": "stage52", "icon": "magnetar", "name": "S052_NAME", "path": "res://scenes/stages/stage52/Stage52.tscn"},
	{"id": "stage53", "icon": "magnetar", "name": "S053_NAME", "path": "res://scenes/stages/stage53/Stage53.tscn"},
	{"id": "stage54", "icon": "magnetar", "name": "S054_NAME", "path": "res://scenes/stages/stage54/Stage54.tscn"},
	{"id": "stage55", "icon": "magnetar", "name": "S055_NAME", "path": "res://scenes/stages/stage55/Stage55.tscn"},
	{"id": "stage56", "icon": "ringed", "name": "S056_NAME", "path": "res://scenes/stages/stage56/Stage56.tscn"},
	{"id": "stage57", "icon": "blaze", "name": "S057_NAME", "path": "res://scenes/stages/stage57/Stage57.tscn"},
	{"id": "stage58", "icon": "magnetar", "name": "S058_NAME", "path": "res://scenes/stages/stage58/Stage58.tscn"},
	{"id": "stage59", "icon": "jet_giant", "name": "S059_NAME", "path": "res://scenes/stages/stage59/Stage59.tscn"},
	{"id": "stage60", "icon": "magnetar", "name": "S060_NAME", "path": "res://scenes/stages/stage60/Stage60.tscn"},
	{"id": "stage61", "icon": "rocky", "name": "S061_NAME", "path": "res://scenes/stages/stage61/Stage61.tscn"},
	{"id": "stage62", "icon": "jet_tgf", "name": "S062_NAME", "path": "res://scenes/stages/stage62/Stage62.tscn"},
	{"id": "stage63", "icon": "gas", "name": "S063_NAME", "path": "res://scenes/stages/stage63/Stage63.tscn"},
	{"id": "stage64", "icon": "magnet", "name": "S064_NAME", "path": "res://scenes/stages/stage64/Stage64.tscn"},
	{"id": "stage65", "icon": "jet_blue", "name": "S065_NAME", "path": "res://scenes/stages/stage65/Stage65.tscn"},
	{"id": "stage66", "icon": "pulsar", "name": "S066_NAME", "path": "res://scenes/stages/stage66/Stage66.tscn"},
	{"id": "stage67", "icon": "blaze", "name": "S067_NAME", "path": "res://scenes/stages/stage67/Stage67.tscn"},
	{"id": "stage68", "icon": "frost", "name": "S068_NAME", "path": "res://scenes/stages/stage68/Stage68.tscn"},
	{"id": "stage69", "icon": "magnetar", "name": "S069_NAME", "path": "res://scenes/stages/stage69/Stage69.tscn"},
	{"id": "stage70", "icon": "blackhole", "name": "S070_NAME", "path": "res://scenes/stages/stage70/Stage70.tscn"},
	{"id": "stage71", "icon": "frost", "name": "S071_NAME", "path": "res://scenes/stages/stage71/Stage71.tscn"},
	{"id": "stage72", "icon": "jet_blue", "name": "S072_NAME", "path": "res://scenes/stages/stage72/Stage72.tscn"},
	{"id": "stage73", "icon": "blaze", "name": "S073_NAME", "path": "res://scenes/stages/stage73/Stage73.tscn"},
	{"id": "stage74", "icon": "blackhole", "name": "S074_NAME", "path": "res://scenes/stages/stage74/Stage74.tscn"},
	{"id": "stage75", "icon": "frb", "name": "S075_NAME", "path": "res://scenes/stages/stage75/Stage75.tscn"},
	{"id": "stage76", "icon": "magnet", "name": "S076_NAME", "path": "res://scenes/stages/stage76/Stage76.tscn"},
	{"id": "stage77", "icon": "ice", "name": "S077_NAME", "path": "res://scenes/stages/stage77/Stage77.tscn"},
	{"id": "stage78", "icon": "ringed", "name": "S078_NAME", "path": "res://scenes/stages/stage78/Stage78.tscn"},
	{"id": "stage79", "icon": "magnetar", "name": "S079_NAME", "path": "res://scenes/stages/stage79/Stage79.tscn"},
	{"id": "stage80", "icon": "jet_blue", "name": "S080_NAME", "path": "res://scenes/stages/stage80/Stage80.tscn"},
	{"id": "stage81", "icon": "blackhole", "name": "S081_NAME", "path": "res://scenes/stages/stage81/Stage81.tscn"},
	{"id": "stage82", "icon": "blackhole", "name": "S082_NAME", "path": "res://scenes/stages/stage82/Stage82.tscn"},
	{"id": "stage83", "icon": "gas", "name": "S083_NAME", "path": "res://scenes/stages/stage83/Stage83.tscn"},
	{"id": "stage84", "icon": "magnetar", "name": "S084_NAME", "path": "res://scenes/stages/stage84/Stage84.tscn"},
	{"id": "stage85", "icon": "blackhole", "name": "S085_NAME", "path": "res://scenes/stages/stage85/Stage85.tscn"},
	{"id": "stage86", "icon": "blackhole", "name": "S086_NAME", "path": "res://scenes/stages/stage86/Stage86.tscn"},
	{"id": "stage87", "icon": "blackhole", "name": "S087_NAME", "path": "res://scenes/stages/stage87/Stage87.tscn"},
	{"id": "stage88", "icon": "blackhole", "name": "S088_NAME", "path": "res://scenes/stages/stage88/Stage88.tscn"},
	{"id": "stage89", "icon": "blackhole", "name": "S089_NAME", "path": "res://scenes/stages/stage89/Stage89.tscn"},
	{"id": "stage90", "icon": "blackhole", "name": "S090_NAME", "path": "res://scenes/stages/stage90/Stage90.tscn"},
	{"id": "stage91", "icon": "blaze", "name": "S091_NAME", "path": "res://scenes/stages/stage91/Stage91.tscn"},
	{"id": "stage92", "icon": "blackhole", "name": "S092_NAME", "path": "res://scenes/stages/stage92/Stage92.tscn"},
	{"id": "stage93", "icon": "sprite", "name": "S093_NAME", "path": "res://scenes/stages/stage93/Stage93.tscn"},
	{"id": "stage94", "icon": "blackhole", "name": "S094_NAME", "path": "res://scenes/stages/stage94/Stage94.tscn"},
	{"id": "stage95", "icon": "magnetar", "name": "S095_NAME", "path": "res://scenes/stages/stage95/Stage95.tscn"},
	{"id": "stage96", "icon": "magnet", "name": "S096_NAME", "path": "res://scenes/stages/stage96/Stage96.tscn"},
	{"id": "stage97", "icon": "blackhole", "name": "S097_NAME", "path": "res://scenes/stages/stage97/Stage97.tscn"},
	{"id": "stage98", "icon": "blackhole", "name": "S098_NAME", "path": "res://scenes/stages/stage98/Stage98.tscn"},
	{"id": "stage99", "icon": "sprite", "name": "S099_NAME", "path": "res://scenes/stages/stage99/Stage99.tscn"},
	{"id": "stage100", "icon": "jet_giant", "name": "S100_NAME", "path": "res://scenes/stages/stage100/Stage100.tscn"},
	{"id": "stage101", "icon": "volcanic", "name": "S101_NAME", "path": "res://scenes/stages/stage101/Stage101.tscn"},
	{"id": "stage102", "icon": "frost", "name": "S102_NAME", "path": "res://scenes/stages/stage102/Stage102.tscn"},
	{"id": "stage103", "icon": "frb", "name": "S103_NAME", "path": "res://scenes/stages/stage103/Stage103.tscn"},
	{"id": "stage104", "icon": "blackhole", "name": "S104_NAME", "path": "res://scenes/stages/stage104/Stage104.tscn"},
	{"id": "stage105", "icon": "magnetar", "name": "S105_NAME", "path": "res://scenes/stages/stage105/Stage105.tscn"},
	{"id": "stage106", "icon": "pulsar", "name": "S106_NAME", "path": "res://scenes/stages/stage106/Stage106.tscn"},
	{"id": "stage107", "icon": "cloud", "name": "S107_NAME", "path": "res://scenes/stages/stage107/Stage107.tscn"},
	{"id": "stage108", "icon": "blackhole", "name": "S108_NAME", "path": "res://scenes/stages/stage108/Stage108.tscn"},
	{"id": "stage109", "icon": "sun", "name": "S109_NAME", "path": "res://scenes/stages/stage109/Stage109.tscn"},
	{"id": "stage110", "icon": "sun", "name": "S110_NAME", "path": "res://scenes/stages/stage110/Stage110.tscn"},
	{"id": "stage111", "icon": "jet_blue", "name": "S111_NAME", "path": "res://scenes/stages/stage111/Stage111.tscn"},
	{"id": "stage112", "icon": "blackhole", "name": "S112_NAME", "path": "res://scenes/stages/stage112/Stage112.tscn"},
	{"id": "stage113", "icon": "cloud", "name": "S113_NAME", "path": "res://scenes/stages/stage113/Stage113.tscn"},
	{"id": "stage114", "icon": "blackhole", "name": "S114_NAME", "path": "res://scenes/stages/stage114/Stage114.tscn"},
	{"id": "stage115", "icon": "sun", "name": "S115_NAME", "path": "res://scenes/stages/stage115/Stage115.tscn"},
	{"id": "stage116", "icon": "frb", "name": "S116_NAME", "path": "res://scenes/stages/stage116/Stage116.tscn"},
	{"id": "stage117", "icon": "magnet", "name": "S117_NAME", "path": "res://scenes/stages/stage117/Stage117.tscn"},
	{"id": "stage118", "icon": "blackhole", "name": "S118_NAME", "path": "res://scenes/stages/stage118/Stage118.tscn"},
	{"id": "stage119", "icon": "blackhole", "name": "S119_NAME", "path": "res://scenes/stages/stage119/Stage119.tscn"},
	{"id": "stage120", "icon": "magnet", "name": "S120_NAME", "path": "res://scenes/stages/stage120/Stage120.tscn"},
	{"id": "stage121", "icon": "jet_blue", "name": "S121_NAME", "path": "res://scenes/stages/stage121/Stage121.tscn"},
	{"id": "stage122", "icon": "jet_giant", "name": "S122_NAME", "path": "res://scenes/stages/stage122/Stage122.tscn"},
	{"id": "stage123", "icon": "jet_tgf", "name": "S123_NAME", "path": "res://scenes/stages/stage123/Stage123.tscn"},
	{"id": "stage124", "icon": "blackhole", "name": "S124_NAME", "path": "res://scenes/stages/stage124/Stage124.tscn"},
	{"id": "stage125", "icon": "jet_blue", "name": "S125_NAME", "path": "res://scenes/stages/stage125/Stage125.tscn"},
	{"id": "stage126", "icon": "sprite", "name": "S126_NAME", "path": "res://scenes/stages/stage126/Stage126.tscn"},
	{"id": "stage127", "icon": "magnetar", "name": "S127_NAME", "path": "res://scenes/stages/stage127/Stage127.tscn"},
	{"id": "stage128", "icon": "magnet", "name": "S128_NAME", "path": "res://scenes/stages/stage128/Stage128.tscn"},
	{"id": "stage129", "icon": "blackhole", "name": "S129_NAME", "path": "res://scenes/stages/stage129/Stage129.tscn"},
	{"id": "stage130", "icon": "blackhole", "name": "S130_NAME", "path": "res://scenes/stages/stage130/Stage130.tscn"},
	{"id": "stage131", "icon": "pulsar", "name": "S131_NAME", "path": "res://scenes/stages/stage131/Stage131.tscn"},
	{"id": "stage132", "icon": "planet", "name": "S132_NAME", "path": "res://scenes/stages/stage132/Stage132.tscn"},
	{"id": "stage133", "icon": "frost", "name": "S133_NAME", "path": "res://scenes/stages/stage133/Stage133.tscn"},
	{"id": "stage134", "icon": "blackhole", "name": "S134_NAME", "path": "res://scenes/stages/stage134/Stage134.tscn"},
	{"id": "stage135", "icon": "sun", "name": "S135_NAME", "path": "res://scenes/stages/stage135/Stage135.tscn"},
	{"id": "stage136", "icon": "magnet", "name": "S136_NAME", "path": "res://scenes/stages/stage136/Stage136.tscn"},
	{"id": "stage137", "icon": "sun", "name": "S137_NAME", "path": "res://scenes/stages/stage137/Stage137.tscn"},
	{"id": "stage138", "icon": "magnetar", "name": "S138_NAME", "path": "res://scenes/stages/stage138/Stage138.tscn"},
	{"id": "stage139", "icon": "blackhole", "name": "S139_NAME", "path": "res://scenes/stages/stage139/Stage139.tscn"},
	{"id": "stage140", "icon": "planet", "name": "S140_NAME", "path": "res://scenes/stages/stage140/Stage140.tscn"},
	{"id": "stage141", "icon": "blaze", "name": "S141_NAME", "path": "res://scenes/stages/stage141/Stage141.tscn"},
	{"id": "stage142", "icon": "sun", "name": "S142_NAME", "path": "res://scenes/stages/stage142/Stage142.tscn"},
	{"id": "stage143", "icon": "magnetar", "name": "S143_NAME", "path": "res://scenes/stages/stage143/Stage143.tscn"},
	{"id": "stage144", "icon": "magnet", "name": "S144_NAME", "path": "res://scenes/stages/stage144/Stage144.tscn"},
	{"id": "stage145", "icon": "sun", "name": "S145_NAME", "path": "res://scenes/stages/stage145/Stage145.tscn"},
	{"id": "stage146", "icon": "pulsar", "name": "S146_NAME", "path": "res://scenes/stages/stage146/Stage146.tscn"},
	{"id": "stage147", "icon": "magnet", "name": "S147_NAME", "path": "res://scenes/stages/stage147/Stage147.tscn"},
	{"id": "stage148", "icon": "magnetar", "name": "S148_NAME", "path": "res://scenes/stages/stage148/Stage148.tscn"},
	{"id": "stage149", "icon": "blackhole", "name": "S149_NAME", "path": "res://scenes/stages/stage149/Stage149.tscn"},
	{"id": "stage150", "icon": "blackhole", "name": "S150_NAME", "path": "res://scenes/stages/stage150/Stage150.tscn"},
]

## 실패 사유 코드 → HUD 문구 (docs/ARCHITECTURE.md 표와 같아야 한다).
const FAIL_TEXT := {
	"PLANET_COLLISION": "FAIL_PLANET",
	"MOON_COLLISION": "FAIL_MOON",
	"HAZARD": "FAIL_HAZARD",
	"BLACK_HOLE": "FAIL_BLACK_HOLE",
	"MAP_OUT": "FAIL_MAP_OUT",
	"PULSAR_COLLISION": "FAIL_PULSAR",
	"HEAT": "FAIL_HEAT",
	"CORONA": "FAIL_CORONA",
	"STORM": "FAIL_STORM",
	"JET": "FAIL_JET",
	"SGR": "FAIL_SGR",
	"LASER": "FAIL_LASER",
	"COMET": "FAIL_COMET",  # T141a: 새 사유는 번역 키(fail_text가 tr)
	"DISK": "FAIL_DISK",
	"COLLAPSE": "FAIL_COLLAPSE",  # T161a 붕괴 블랙홀 시간 초과
	"FLARE": "FAIL_FLARE",  # T145b 거대 플레어 마그네타 거대 링
}

## 아이템(T19). 준비 단계에 중력원(gravity_source) 하나에 하나씩 걸면 그 판 동안 그 천체 중력에 mult를 곱한다.
## 표 순서 = 화면 순서 = 숫자 키(1, 2, ...). icon·color는 T20 화면(아이템 바·걸린 천체 링)이 쓴다.
const ITEMS := {
## name·short·desc = 번역 키(보여 줄 때 tr()). short = 압축 버튼(3종 이상) 안내 줄 이름, desc = 고를 때 안내 줄에 보이는 효과.
	"gravity_up": {"name": "ITEM_GRAVITY_UP", "short": "ITEM_GRAVITY_UP_SHORT", "desc": "ITEM_GRAVITY_UP_DESC", "mult": 1.5,
		"icon": "res://assets/svg/ui/item_gravity_up.svg", "color": Color("#FF4D5E")},
	"gravity_down": {"name": "ITEM_GRAVITY_DOWN", "short": "ITEM_GRAVITY_DOWN_SHORT", "desc": "ITEM_GRAVITY_DOWN_DESC", "mult": 0.5,
		"icon": "res://assets/svg/ui/item_gravity_down.svg", "color": Color("#4FD1FF")},
	# T29 단원 2 아이템. 펄서에도 걸린다(꺼진 동안은 0 × 배율 = 0).
	"gravity_off": {"name": "ITEM_GRAVITY_OFF", "short": "ITEM_GRAVITY_OFF_SHORT", "desc": "ITEM_GRAVITY_OFF_DESC", "mult": 0.0,
		"icon": "res://assets/svg/ui/item_gravity_off.svg", "color": Color("#9AA4B2")},
	"gravity_invert": {"name": "ITEM_GRAVITY_INVERT", "short": "ITEM_GRAVITY_INVERT_SHORT", "desc": "ITEM_GRAVITY_INVERT_DESC", "mult": -1.0,
		"icon": "res://assets/svg/ui/item_gravity_invert.svg", "color": Color("#FF6FD8")},
	# T36 단원 3 아이템. target "ability" = 능력 행성(얼음·화염)에만 걸린다. 배율 1(중력 그대로), 효과는 StageBase가
	# 그 행성의 ability_on을 끈다(능력 판정·특수 효과 함께). target이 없으면 모든 중력원(item_fits).
	"ability_off": {"name": "ITEM_ABILITY_OFF", "short": "ITEM_ABILITY_OFF_SHORT", "desc": "ITEM_ABILITY_OFF_DESC", "mult": 1.0, "target": "ability",
		"icon": "res://assets/svg/ui/item_ability_off.svg", "color": Color("#B8F04A")},
	# T56 우주선 아이템. target "ship" = 천체가 아니라 우주선에 건다(아이템 바 버튼·숫자 키로 바로, 종류마다 하나).
	# 건 아이템 사전에서 키 = ship_key(id)("@" + id). 효과는 StageBase(_apply_ship_items·보호막). 표 끝에 붙여 기존 숫자 키를 지킨다.
	"fuel_boost": {"name": "ITEM_FUEL_BOOST", "short": "ITEM_FUEL_BOOST_SHORT", "desc": "ITEM_FUEL_BOOST_DESC", "mult": 1.0, "target": "ship",
		"icon": "res://assets/svg/ui/item_fuel_boost.svg", "color": Color("#FFB547")},
	"shield": {"name": "ITEM_SHIELD", "short": "ITEM_SHIELD_SHORT", "desc": "ITEM_SHIELD_DESC", "mult": 1.0, "target": "ship",
		"icon": "res://assets/svg/ui/item_shield.svg", "color": Color("#A9B3FF")},
}
## 우주선 아이템 키 접두사(T56). 노드 경로는 "@"로 시작하지 않는다.
const SHIP_KEY_PREFIX := "@"
## 단원 마지막 스테이지를 **처음** 클리어하면 받는 아이템. 받은 것은 last_reward에 남는다(HUD 클리어 패널 안내).
const UNIT_REWARDS := {
	# T56 보상 표(사람 2026-12-08): 초반엔 실제로 돕는 우주선 아이템, 기존 5종은 30부터. 15·25 없음, 35·40은 T63·T70.
	"stage10": {"fuel_boost": 2},
	"stage20": {"shield": 2},
	"stage30": {"gravity_up": 1, "gravity_down": 1, "gravity_off": 1, "gravity_invert": 1, "ability_off": 1},
	# INBOX 2026-12-22 18:15 보상표(35~140): 다음 다섯 칸 지름길이 쓰는 아이템(개수만큼) + 그 구간이 안 쓰는 곁들임 1~2
	# + 가끔 연료·보호막 보너스. 표와 근거: docs/tasks/INBOX-unit-rewards.md. 새 단원 끝 칸도 같은 규칙.
	"stage35": {"gravity_up": 1, "gravity_invert": 1, "gravity_down": 1},
	"stage40": {"ability_off": 1, "gravity_off": 1, "gravity_down": 1, "gravity_up": 1, "fuel_boost": 1},
	"stage45": {"ability_off": 2, "gravity_up": 1, "gravity_invert": 1, "gravity_down": 1},
	"stage50": {"gravity_down": 1, "gravity_off": 1, "ability_off": 1},
	"stage55": {"gravity_off": 1, "gravity_down": 2, "gravity_up": 1, "shield": 1},
	"stage60": {"ability_off": 2, "gravity_down": 1, "gravity_invert": 1},
	"stage65": {"ability_off": 1, "gravity_down": 2, "gravity_off": 1, "gravity_up": 1},
	"stage70": {"ability_off": 1, "gravity_down": 1, "gravity_off": 1, "gravity_invert": 1, "fuel_boost": 1},
	"stage75": {"ability_off": 3, "gravity_down": 1, "gravity_up": 1},
	"stage80": {"gravity_up": 1, "gravity_down": 1, "ability_off": 1, "gravity_off": 1},
	"stage85": {"ability_off": 2, "gravity_down": 1, "gravity_invert": 1, "shield": 1},
	"stage90": {"gravity_off": 1, "gravity_down": 1, "ability_off": 1, "gravity_up": 1},
	"stage95": {"ability_off": 1, "gravity_down": 1, "gravity_off": 1},
	"stage100": {"ability_off": 3, "gravity_off": 1, "gravity_invert": 1, "fuel_boost": 1},
	"stage105": {"ability_off": 2, "gravity_down": 1, "gravity_up": 1, "shield": 1},
	"stage110": {"ability_off": 3, "gravity_off": 1, "gravity_down": 1},
	"stage115": {"ability_off": 4, "gravity_invert": 1, "gravity_off": 1, "fuel_boost": 1},
	"stage120": {"ability_off": 4, "gravity_down": 1, "gravity_up": 1},
	"stage125": {"ability_off": 3, "gravity_down": 1, "gravity_off": 1, "shield": 1},
	"stage130": {"ability_off": 3, "gravity_down": 1, "gravity_invert": 1},
	"stage135": {"ability_off": 3, "gravity_down": 1, "gravity_up": 1, "gravity_off": 1, "fuel_boost": 1},
	# 141~145 지름길(141 약화 · 142·143·144·145 무효) + 곁들임 역중력 + 보너스 보호막 (T156e).
	"stage140": {"ability_off": 4, "gravity_down": 1, "gravity_invert": 1, "shield": 1},
	# 146~150 지름길(146·148 무효 · 147·149 약화, 150은 지름길 없음 — T162e) + 곁들임 강화 (T162e).
	"stage145": {"ability_off": 2, "gravity_down": 2, "gravity_up": 1},
}
const INVENTORY_SECTION := "inventory"

## 개발 중 전 칸 해금(2026-12-05 사람 지시). true면 선택 화면에서 클리어와 무관하게 모든 칸을 고를 수 있다.
## 클리어 기록·별·단원 보상은 그대로 저장된다. FlowRunner는 해금 검사를 위해 끈다.
## 2026-12-28: 기본은 꺼짐. 프로젝트 폴더에 빈 파일 `dev_unlock`(git 제외)이 있고 에디터용 Godot으로 돌릴 때만 켜진다 — 받은 사람과 내보낸 빌드는 늘 잠김.
var dev_unlock_all := OS.has_feature("editor") and FileAccess.file_exists("res://dev_unlock")
## ReplayRunner가 켠다. 켜져 있으면 저장하지 않고 키 입력을 무시한다.
var replay_mode := false
var current_stage_id := ""
## 이번 방문(goto_stage 뒤)에 깬 스테이지 id. 선택 화면이 다음 칸을 열지 정한다.
var cleared_this_visit := ""
## 선택 화면이 처음 열 칸(-1 = 진행도 기본). goto_stage_select가 정하고 StageSelect가 한 번 쓰고 지운다.
var select_focus_slot := -1
## 마지막 record_clear가 준 단원 보상 {아이템 id: 개수}(없으면 빈 사전).
var last_reward := {}
## 이번 클리어의 구조 {index: Rescues.LIST 줄 번호, item·bonus: 처음 구조에 받은 우주선·행성 아이템 id("" = 이미 구한 칸)}. 구조 없으면 빈 사전(HUD 클리어 패널).
var last_rescue := {}

## 지금 은하 id(GALAXIES). 저장 섹션 접두사와 테마를 정한다.
var galaxy := DEFAULT_GALAXY
var _cfg := ConfigFile.new()
var _sky: ShaderMaterial
## 지금 스테이지에 건 아이템(메모리만, 디스크에 저장하지 않음). R(재시작)을 넘어 유지되고, 다른 스테이지·선택·메뉴로 가면 지운다.
var _armed_stage := ""
var _armed := {}  # 스테이지 루트 기준 노드 경로(String) -> 아이템 id


func _ready() -> void:
	apply_theme()
	load_progress()
	TranslationServer.set_locale(locale())
	Keys.load_prefs()
	UiKit.apply_locale_fonts()
	process_mode = Node.PROCESS_MODE_ALWAYS  # 스테이지를 멈춘 동안에도 F11
	if fullscreen():
		_apply_fullscreen()
	_quiet_window()


## 조용한 창(사람 2026-12-17, 영화 보는 동안): `loop/QUIET_WINDOW` 파일이 있고 에디터에서 실행한 게임이면
## 게임 창을 화면 밖에 두고 포커스를 뺏지 않으며 소리를 끈다. 그림은 계속 그려져 MCP 게임 스크린샷은 그대로 된다.
## 배포판(에디터 아님)에는 영향 없음. 끄려면 파일을 지운다.
## 루프 자동(INBOX 2026-12-19 10:05): `loop.ps1`이 도는 동안 `loop/LOOP_ACTIVE`(내용 = 루프 PID)를 두면
## 그 PID가 살아 있을 때만 같은 조용한 창이 켜진다. 루프가 잘려 파일이 남아도 PID가 죽었으면 평소대로.
func _quiet_window() -> void:
	if not OS.is_debug_build():
		return
	if not FileAccess.file_exists("res://loop/QUIET_WINDOW") and not _loop_active():
		return
	if DisplayServer.get_name() == "headless":
		return
	print("[quiet] mute + no focus (embedded=%s)" % Engine.is_embedded_in_editor())
	AudioServer.set_bus_mute(0, true)
	DisplayServer.window_set_flag(DisplayServer.WINDOW_FLAG_NO_FOCUS, true)
	if Engine.is_embedded_in_editor():
		return  # 에디터 Game 탭에 박힌 창은 옮길 수 없다(소리·포커스만).
	# 에디터가 창 자리를 정한 뒤에 옮긴다(몇 프레임 동안 다시 맞춤).
	# 모든 화면의 오른쪽 끝 너머(음수 큰 값은 Windows가 막음).
	var right := 0
	for sc in DisplayServer.get_screen_count():
		var r := DisplayServer.screen_get_usable_rect(sc)
		right = maxi(right, r.end.x)
	for i in 10:
		DisplayServer.window_set_position(Vector2i(right + 200, 0))
		await get_tree().process_frame


## `loop/LOOP_ACTIVE`의 PID가 살아 있는 프로세스인가(루프가 도는 중인가).
func _loop_active() -> bool:
	var path := "res://loop/LOOP_ACTIVE"
	if not FileAccess.file_exists(path):
		return false
	var pid := FileAccess.get_file_as_string(path).strip_edges().to_int()
	if pid <= 0:
		return false
	# OS.is_process_running는 Godot가 띄운 프로세스만 알아서(Windows) tasklist로 본다. PID 재사용 대비 이름도 확인.
	var out := []
	OS.execute("tasklist", ["/FI", "PID eq %d" % pid, "/NH", "/FO", "CSV"], out)
	var line := ("".join(out)).to_lower()
	return ("\"%d\"" % pid) in line and ("powershell" in line or "pwsh" in line)


## 언어가 바뀌면 한중일 글꼴 순서를 그 언어 먼저로(UiKit, INBOX 2026-12-14 글꼴).
func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSLATION_CHANGED:
		UiKit.apply_locale_fonts()


## 디스크에서 진행도를 읽는다(없으면 빈 상태).
## T105: 은하 접두사(`/`) 없는 옛 섹션(`stage1`, `inventory` …)은 `milkyway/<섹션>`으로 한 번 옮기고 저장한다(새 섹션 값이 있으면 그것이 이김).
## 1차 형식(`stars` 1~3)은 그 뒤에 `cleared = stars > 0`, `star = false`로 옮긴다.
func load_progress() -> void:
	_cfg = ConfigFile.new()
	_cfg.load(SAVE_PATH)
	var migrated := false
	for old_sec in _cfg.get_sections():
		if "/" in old_sec:
			continue
		var new_sec := DEFAULT_GALAXY + "/" + old_sec
		for key in _cfg.get_section_keys(old_sec):
			if not _cfg.has_section_key(new_sec, key):
				_cfg.set_value(new_sec, key, _cfg.get_value(old_sec, key))
		_cfg.erase_section(old_sec)
		migrated = true
	var prefix := galaxy + "/"
	for full in _cfg.get_sections():
		if not full.begins_with(prefix):
			continue
		var id := full.trim_prefix(prefix)
		if _cfg.has_section_key(full, "stars"):
			var old := int(_cfg.get_value(full, "stars", 0))
			_cfg.set_value(full, "cleared", is_cleared(id) or old > 0)
			_cfg.set_value(full, "star", has_star(id))
			_cfg.erase_section_key(full, "stars")
			migrated = true
	if migrated:
		_cfg.save(SAVE_PATH)


## 저장 파일 섹션 이름(T105): "<은하 id>/<이름>". 이름 = 스테이지 id 또는 INVENTORY_SECTION. 모든 _cfg 접근은 이걸 거친다.
func sec(name: String) -> String:
	return galaxy + "/" + name


## 지금 은하의 테마 표(GalaxyTheme)를 별 배경 공유 재질에 씌운다. 재질을 붙잡아 두어 모든 씬이 같은 인스턴스를 쓴다.
func apply_theme() -> void:
	var t: Dictionary = GalaxyTheme.get_theme(galaxy_info().theme)
	_sky = load(SKY_MATERIAL)
	_sky.set_shader_parameter("bg_a", t.sky_top)
	_sky.set_shader_parameter("bg_b", t.sky_bottom)
	_sky.set_shader_parameter("star_color", t.sky_star)


## 지금 은하의 GALAXIES 항목.
func galaxy_info() -> Dictionary:
	for g in GALAXIES:
		if g.id == galaxy:
			return g
	return GALAXIES[0]


# --- 조회 ---------------------------------------------------------------

func stage_index(id: String) -> int:
	for i in STAGES.size():
		if STAGES[i].id == id:
			return i
	return -1


func slot_id(i: int) -> String:
	return "stage%d" % (i + 1)


## 만든 스테이지 id의 칸 번호(0부터). STAGES 목록 위치가 아니다(T66: 35를 건너뛰어 36이 목록 35번째). 없으면 -1.
func slot_of(id: String) -> int:
	if stage_index(id) < 0 or not id.begins_with("stage"):
		return -1
	return id.trim_prefix("stage").to_int() - 1


## 칸 i가 열렸는가: 첫 칸이거나 앞 칸을 클리어했다. (스테이지가 만들어졌는지와 무관)
func is_slot_unlocked(i: int) -> bool:
	return dev_unlock_all or i == 0 or is_cleared(slot_id(i - 1))


## 선택 화면에 보이는 단원 수(사람 2026-12-28: 안 열린 단원은 있는지도 모르게). 첫 칸이 열렸거나 깬 칸이 있는 마지막 단원까지.
func open_unit_count() -> int:
	for p in range(UNITS.size() - 1, 0, -1):
		var first := int(UNITS[p].first) - 1
		if is_slot_unlocked(first):
			return p + 1
		for i in range(first, int(UNITS[p].last)):
			if is_cleared(slot_id(i)):
				return p + 1
	return 1


## 모은 별 글자. 전체 칸 수는 마지막 칸을 깬 뒤에만 보인다(총 몇 개인지 미리 알려 주지 않는다 — 사람 2026-12-28).
func star_text() -> String:
	if dev_unlock_all or is_cleared(slot_id(SLOT_COUNT - 1)):
		return "★ %d / %d" % [total_stars(), SLOT_COUNT]
	return "★ %d" % total_stars()


## 칸 i(0부터)가 속한 단원 번호. 표 밖이면 0.
func unit_of(i: int) -> int:
	for u in UNITS:
		if i + 1 >= int(u.first) and i + 1 <= int(u.last):
			return int(u.unit)
	return 0


func is_final_stage(id: String) -> bool:
	return id == slot_id(SLOT_COUNT - 1)


## 별을 얻은 칸 수 (칸마다 최대 1개).
func total_stars() -> int:
	var n := 0
	for i in SLOT_COUNT:
		if has_star(slot_id(i)):
			n += 1
	return n


func is_unlocked(id: String) -> bool:
	var i := stage_index(id)
	if i < 0:
		return false
	if i == 0 or dev_unlock_all:
		return true
	return is_cleared(STAGES[i - 1].id)


func is_cleared(id: String) -> bool:
	return bool(_cfg.get_value(sec(id), "cleared", false))


func has_star(id: String) -> bool:
	return bool(_cfg.get_value(sec(id), "star", false))


## 구조 캡슐(T118a): 스테이지 id에서 한 번이라도 구조했는가(저장 키 `rescued`).
func is_rescued(id: String) -> bool:
	return bool(_cfg.get_value(sec(id), "rescued", false))


## 도감에 모인 생명체 수(Rescues.LIST 중 구조한 칸).
func rescue_count() -> int:
	var n := 0
	for r in Rescues.LIST:
		if r.stage != "" and is_rescued(r.stage):
			n += 1
	return n


## 구조한 채 클리어(StageBase.win, record_clear 전에 부른다). 리플레이 모드·테스트 씬은 기록하지 않는다.
## 그 칸을 **처음** 구조하면 표의 item ×2 + bonus ×1(Rescues.ITEM_N·BONUS_N, 사람 2026-12-28). 다시 구조하면 주지 않는다.
func record_rescue(id: String) -> void:
	if replay_mode or stage_index(id) < 0:
		return
	var i := Rescues.index_of(id)
	if i < 0:
		push_error("GameState: Rescues.LIST에 없는 구조 칸: %s" % id)
		return
	var item := ""
	var bonus := ""
	if not is_rescued(id):
		item = Rescues.LIST[i].item
		bonus = Rescues.LIST[i].bonus
		_cfg.set_value(sec(INVENTORY_SECTION), item, item_count(item) + Rescues.ITEM_N)
		_cfg.set_value(sec(INVENTORY_SECTION), bonus, item_count(bonus) + Rescues.BONUS_N)
	last_rescue = {"index": i, "item": item, "bonus": bonus}
	_cfg.set_value(sec(id), "rescued", true)
	_cfg.save(SAVE_PATH)


## 황도 12궁(core/Zodiac.gd): 이 스테이지의 별자리를 찾았는가(저장 키 `sign`).
func has_sign(id: String) -> bool:
	return bool(_cfg.get_value(sec(id), "sign", false))


func sign_count() -> int:
	var n := 0
	for z in Zodiac.LIST:
		n += 1 if has_sign(z.stage) else 0
	return n


## 찾은 순간 바로 저장한다(그 판의 결과와 상관없음). 리플레이 모드·표에 없는 스테이지는 저장하지 않는다.
func record_sign(id: String) -> void:
	if replay_mode or Zodiac.index_of(id) < 0:
		return
	_cfg.set_value(sec(id), "sign", true)
	_cfg.save(SAVE_PATH)


# --- 우주선 꾸미기(core/Skins.gd) -----------------------------------------

const SKIN_SECTION := "skins"


## 조건을 실제로 채웠는가(개발용 전 칸 해금과 무관 — 알림은 이것만 본다).
func _skin_met(e: Dictionary) -> bool:
	if e.is_empty():
		return false
	if e.need.is_empty():
		return true
	match e.need[0]:
		"stars":
			return total_stars() >= e.need[1]
		"signs":
			return sign_count() >= e.need[1]
		"rescues":
			return rescue_count() >= e.need[1] and _friend_rescued(e.id)
	return false


func _friend_rescued(id: String) -> bool:
	for r in Rescues.LIST:
		if r.tex == id:
			return is_rescued(r.stage)
	return false


## 고를 수 있는가. 개발용 전 칸 해금(dev_unlock_all) 동안은 모두 열어 본다.
func is_skin_open(part: String, id: String) -> bool:
	var e := Skins.find(part, id)
	return not e.is_empty() and (dev_unlock_all or _skin_met(e))


## 지금 입은 것의 id("" = 기본). 리플레이 모드·잠긴 것·모르는 값은 기본.
func skin(part: String) -> String:
	if replay_mode:
		return ""
	var id := str(_cfg.get_value(sec(SKIN_SECTION), part, ""))
	return id if is_skin_open(part, id) else ""


func skins() -> Dictionary:
	var out := {}
	for part: String in Skins.PARTS:
		out[part] = skin(part)
	return out


func set_skin(part: String, id: String) -> void:
	if replay_mode or not is_skin_open(part, id):
		return
	_cfg.set_value(sec(SKIN_SECTION), part, id)
	_cfg.save(SAVE_PATH)


## 잠긴 항목의 조건 글. 별은 다음 하나만 숫자, 그 뒤는 ???(전체 칸 수를 짐작하지 못하게). 마지막(전체 칸 수와 같은 수)은 끝까지 깨기 전엔 ???.
func skin_need_text(part: String, id: String) -> String:
	var e := Skins.find(part, id)
	match e.need[0]:
		"signs":
			return tr("UI_NEED_SIGNS")
		"rescues":
			return tr("UI_NEED_RESCUES") if rescue_count() < e.need[1] else tr("UI_NEED_FRIEND")
	var next := 1 << 30
	for p: String in Skins.PARTS:
		for x: Dictionary in Skins.LIST[p]:
			if not x.need.is_empty() and x.need[0] == "stars" and x.need[1] > total_stars():
				next = mini(next, x.need[1])
	var shown: bool = e.need[1] == next and (next < SLOT_COUNT or is_cleared(slot_id(SLOT_COUNT - 1)))
	return tr("UI_NEED_STARS") % (str(e.need[1]) if shown else "???")


## 새로 열렸는데 아직 알리지 않은 것의 이름들. 펫은 열두 줄을 한 이름으로 묶는다.
func new_unlocks() -> PackedStringArray:
	var out: PackedStringArray = []
	if replay_mode:
		return out
	var seen: PackedStringArray = _cfg.get_value(sec(SKIN_SECTION), "seen", PackedStringArray())
	for part: String in Skins.PARTS:
		for e: Dictionary in Skins.LIST[part]:
			if e.need.is_empty() or seen.has(part + "/" + e.id) or not _skin_met(e):
				continue
			var nm := tr(e.name) if part in ["hull", "flame"] else tr(Skins.PART_NAMES[part])
			if not out.has(nm):
				out.append(nm)
	return out


func mark_unlocks_seen() -> void:
	if replay_mode or new_unlocks().is_empty():
		return
	var seen: PackedStringArray = []
	for part: String in Skins.PARTS:
		for e: Dictionary in Skins.LIST[part]:
			if not e.need.is_empty() and _skin_met(e):
				seen.append(part + "/" + e.id)
	_cfg.set_value(sec(SKIN_SECTION), "seen", seen)
	_cfg.save(SAVE_PATH)


func get_best_fuel(id: String) -> float:
	return float(_cfg.get_value(sec(id), "best_fuel", 0.0))


func has_next_stage(id: String) -> bool:
	var i := stage_index(id)
	return i >= 0 and i + 1 < STAGES.size()


## 단원 끝 첫 클리어 보상 {아이템 id: 개수}(UNIT_REWARDS 표). 없으면 빈 사전. T56에서 무작위 보상을 없앴다.
func unit_reward(id: String) -> Dictionary:
	return UNIT_REWARDS.get(id, {}).duplicate()


func fail_text(reason: String) -> String:
	return tr(FAIL_TEXT.get(reason, reason))


# --- 아이템 ---------------------------------------------------------

func item_count(item: String) -> int:
	return int(_cfg.get_value(sec(INVENTORY_SECTION), item, 0))


## 아이템 바에 보일 아이템: 받은 적 있는(인벤토리에 키가 있는) 것만, ITEMS 표 순서(= 숫자 키). T29.
## 새 아이템은 표 뒤에 붙으므로 먼저 받은 아이템의 숫자 키는 바뀌지 않는다.
func shown_items() -> Array:
	var out := []
	for item in ITEMS:
		if _cfg.has_section_key(sec(INVENTORY_SECTION), item):
			out.append(item)
	return out


## 인벤토리에 아이템이 하나라도 있는가(T20: 없으면 준비 단계 아이템 바를 만들지 않는다).
func has_any_item() -> bool:
	for item in ITEMS:
		if item_count(item) > 0:
			return true
	return false


## 이 아이템을 이 노드(중력원)에 걸 수 있는가. target "ability" = 능력 행성만(T36).
func item_fits(item: String, node: Node) -> bool:
	if not ITEMS.has(item) or node == null:
		return false
	# T42: 능력 무효는 능력 행성(얼음·화염·자기장)과 가스 구름(is_ability_object), 그 밖의 아이템은 중력원만.
	if ITEMS[item].get("target", "") == "ability":
		return node.has_method("is_ability_object")
	if is_ship_item(item):
		return node.is_in_group("player")
	return node.is_in_group(Gravity.GROUP)


## 우주선에 거는 아이템인가(T56, 표 target "ship").
func is_ship_item(item: String) -> bool:
	return ITEMS.has(item) and ITEMS[item].get("target", "") == "ship"


## 건 아이템 사전에서 우주선 아이템의 키(T56).
func ship_key(item: String) -> String:
	return SHIP_KEY_PREFIX + item


func item_mult(item: String) -> float:
	return float(ITEMS[item].mult) if ITEMS.has(item) else 1.0


## 이 스테이지에 건 아이템 {노드 경로: 아이템 id}(복사본).
func armed_items(id: String) -> Dictionary:
	return _armed.duplicate() if id == _armed_stage else {}


## 더 걸 수 있는 개수 = 인벤토리 - 이 스테이지에 이미 건 같은 아이템 수.
func available_count(id: String, item: String) -> int:
	var used := 0
	for p in armed_items(id):
		if _armed[p] == item:
			used += 1
	return item_count(item) - used


## 천체(노드 경로)에 아이템을 건다. 한 천체에 하나만: 이미 걸려 있으면 바꾼다. 개수가 모자라면 false.
func arm_item(id: String, path: String, item: String) -> bool:
	if not ITEMS.has(item):
		return false
	if id != _armed_stage:
		_armed_stage = id
		_armed = {}
	var prev: String = _armed.get(path, "")
	if prev == item:
		return true
	_armed.erase(path)
	if available_count(id, item) <= 0:
		if prev != "":
			_armed[path] = prev
		return false
	_armed[path] = item
	return true


func disarm_item(id: String, path: String) -> void:
	if id == _armed_stage:
		_armed.erase(path)


func clear_armed() -> void:
	_armed_stage = ""
	_armed = {}


## 테스트(FlowRunner)용: 인벤토리 개수를 직접 정한다.
func set_item_count(item: String, n: int) -> void:
	_cfg.set_value(sec(INVENTORY_SECTION), item, maxi(n, 0))
	_cfg.save(SAVE_PATH)


# --- 기록 ---------------------------------------------------------------

## 클리어 기록. 별과 최고 남은 연료는 한 번 얻으면 유지된다.
func record_clear(id: String, star: bool, fuel_ratio: float) -> void:
	last_reward = {}
	if replay_mode or stage_index(id) < 0:
		return
	cleared_this_visit = id
	var first_clear := not is_cleared(id)
	# 건 아이템은 클리어하는 순간에만 소모된다(실패·R은 그대로, 2차 공통 주의점 5).
	for p in armed_items(id):
		var item: String = _armed[p]
		_cfg.set_value(sec(INVENTORY_SECTION), item, maxi(item_count(item) - 1, 0))
	if id == _armed_stage:
		clear_armed()
	if first_clear:
		var reward := unit_reward(id)
		for item in reward:
			_cfg.set_value(sec(INVENTORY_SECTION), item, item_count(item) + int(reward[item]))
		last_reward = reward
	if first_clear:
		_cfg.set_value(sec(id), "first_clear_attempts", int(get_stat(id, "attempts")))
		_cfg.set_value(sec(id), "first_clear_seconds", get_stat(id, "play_seconds"))
	_cfg.set_value(sec(id), "cleared", true)
	_cfg.set_value(sec(id), "star", star or has_star(id))
	_cfg.set_value(sec(id), "best_fuel", maxf(fuel_ratio, get_best_fuel(id)))
	_cfg.save(SAVE_PATH)


## 플레이 기록(T38, 플레이 테스트용, 화면 표시 없음). 보는 법: tools/playstats.py.
## attempts = 출발 횟수, play_seconds = 머문 시간 합(준비 단계·결과 패널 포함, StageBase가 센 물리 프레임 × DT),
## first_clear_attempts·first_clear_seconds = 첫 클리어 순간의 두 값. 리플레이 모드·테스트 씬은 기록하지 않는다.
func get_stat(id: String, key: String) -> float:
	return float(_cfg.get_value(sec(id), key, 0))


func _stats_on(id: String) -> bool:
	return not replay_mode and stage_index(id) >= 0


func record_launch(id: String) -> void:
	if not _stats_on(id):
		return
	_cfg.set_value(sec(id), "attempts", int(get_stat(id, "attempts")) + 1)
	_cfg.save(SAVE_PATH)


## save=false면 바로 뒤 record_clear가 저장한다.
func add_play_seconds(id: String, seconds: float, save := true) -> void:
	if not _stats_on(id) or seconds <= 0.0:
		return
	_cfg.set_value(sec(id), "play_seconds", snappedf(get_stat(id, "play_seconds") + seconds, 0.01))
	if save:
		_cfg.save(SAVE_PATH)


## 진행도 초기화(인벤토리·건 아이템 포함). 테스트(FlowRunner)용.
## 화면 설정(은하와 무관): 섹션 "ui/prefs". 이름에 "/"가 있어 load_progress의 옛 섹션 옮기기에 걸리지 않는다.
const PREFS_SECTION := "ui/prefs"


func get_pref(key: String, default: Variant = null) -> Variant:
	return _cfg.get_value(PREFS_SECTION, key, default)


## 리플레이 중에는 저장하지 않는다(사람 세이브를 건드리지 않게).
func set_pref(key: String, value: Variant) -> void:
	if replay_mode:
		return
	_cfg.set_value(PREFS_SECTION, key, value)
	_cfg.save(SAVE_PATH)


## 게임 언어(strings.csv 머리줄과 같은 순서). 설정 화면에서 고르고, 고른 적이 없으면 영어(사람 2026-12-28).
const LOCALES: Array[String] = ["en", "ko", "ja", "zh_CN", "zh_TW", "es", "fr", "de", "pt_BR", "ru", "pl", "tr", "it"]


func locale() -> String:
	var l := str(get_pref("locale", LOCALES[0]))
	return l if l in LOCALES else LOCALES[0]


## 해답 문서(GitHub, 게임 언어). 실패 쪽지 = SOLUTION_TRIES번 출발한 뒤부터, 스테이지 선택 = 깬 칸도(사람 2026-12-30).
const SOLUTION_URL := "https://github.com/seuthootDev/Gravita/blob/main/docs/solutions/%s/stage-%03d.md"
const SOLUTION_TRIES := 5


func solution_url(id: String) -> String:
	return SOLUTION_URL % [locale(), slot_of(id) + 1]


func solution_ready(id: String, or_cleared := false) -> bool:
	return slot_of(id) >= 0 and (int(get_stat(id, "attempts")) >= SOLUTION_TRIES or (or_cleared and is_cleared(id)))


func open_solution(id: String) -> void:
	OS.shell_open(solution_url(id))


func set_locale(l: String) -> void:
	set_pref("locale", l)
	TranslationServer.set_locale(l)


## 전체 화면(사람 2026-12-31): 설정 또는 F11·Alt+Enter. 처음 = 창. 에디터에 박힌 창과 headless는 바꾸지 않는다.
signal fullscreen_changed(on: bool)
var _window_mode := DisplayServer.WINDOW_MODE_WINDOWED  # 전체 화면을 끄면 돌아갈 창 상태와 자리
var _window_rect := Rect2i()


func fullscreen() -> bool:
	return bool(get_pref("fullscreen", false))


func set_fullscreen(on: bool) -> void:
	set_pref("fullscreen", on)
	_apply_fullscreen()
	fullscreen_changed.emit(on)


func _apply_fullscreen() -> void:
	if DisplayServer.get_name() == "headless" or Engine.is_embedded_in_editor():
		return
	if fullscreen():
		if DisplayServer.window_get_mode() != DisplayServer.WINDOW_MODE_FULLSCREEN:
			_window_mode = DisplayServer.window_get_mode()
			_window_rect = Rect2i(DisplayServer.window_get_position(), DisplayServer.window_get_size())
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
		return
	DisplayServer.window_set_mode(_window_mode)
	if _window_mode == DisplayServer.WINDOW_MODE_WINDOWED and _window_rect.has_area():
		DisplayServer.window_set_size(_window_rect.size)
		DisplayServer.window_set_position(_window_rect.position)


func _input(event: InputEvent) -> void:
	var k := event as InputEventKey
	if k and k.pressed and not k.echo and (k.keycode == KEY_F11 or (k.alt_pressed and k.keycode in [KEY_ENTER, KEY_KP_ENTER])):
		get_viewport().set_input_as_handled()
		set_fullscreen(not fullscreen())


func reset_progress() -> void:
	_cfg = ConfigFile.new()
	clear_armed()
	_cfg.save(SAVE_PATH)


# --- 씬 전환 ------------------------------------------------------------

func goto_menu() -> void:
	current_stage_id = ""
	clear_armed()
	get_tree().change_scene_to_file(MENU_SCENE)


func goto_stage_select() -> void:
	# 사람 2026-12-13: 게임 화면에서 선택 화면으로 가면 진행도 끝 단원이 아니라 하던 스테이지의 단원·칸을 연다.
	# 이번에 깨고 나왔으면 다음 칸(T22·T95b: 깬 뒤 "스테이지 선택" = 새로 열린 칸의 단원).
	select_focus_slot = -1
	if current_stage_id != "" and stage_index(current_stage_id) >= 0:
		var s := slot_of(current_stage_id)
		if cleared_this_visit == current_stage_id and s + 1 < SLOT_COUNT and stage_index(slot_id(s + 1)) >= 0:
			s += 1
		select_focus_slot = s
	current_stage_id = ""
	clear_armed()
	get_tree().change_scene_to_file(SELECT_SCENE)


func goto_rescue_book() -> void:
	current_stage_id = ""
	clear_armed()
	get_tree().change_scene_to_file(RESCUE_BOOK_SCENE)


func goto_zodiac_book() -> void:
	current_stage_id = ""
	clear_armed()
	get_tree().change_scene_to_file(ZODIAC_BOOK_SCENE)


func goto_ship_dress() -> void:
	current_stage_id = ""
	clear_armed()
	get_tree().change_scene_to_file(SHIP_DRESS_SCENE)


func goto_settings() -> void:
	current_stage_id = ""
	clear_armed()
	get_tree().change_scene_to_file(SETTINGS_SCENE)


func goto_licenses() -> void:
	current_stage_id = ""
	clear_armed()
	get_tree().change_scene_to_file(LICENSES_SCENE)


func goto_credits() -> void:
	current_stage_id = ""
	clear_armed()
	get_tree().change_scene_to_file(CREDITS_SCENE)


func goto_stage(id: String) -> void:
	var i := stage_index(id)
	if i < 0:
		push_error("GameState: 알 수 없는 스테이지 id: %s" % id)
		return
	if id != _armed_stage:
		clear_armed()
	current_stage_id = id
	cleared_this_visit = ""
	get_tree().change_scene_to_file(STAGES[i].path)


func goto_next_stage() -> void:
	if has_next_stage(current_stage_id):
		goto_stage(STAGES[stage_index(current_stage_id) + 1].id)
	else:
		goto_stage_select()


func restart_stage() -> void:
	get_tree().reload_current_scene()
