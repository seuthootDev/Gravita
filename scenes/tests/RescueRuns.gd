extends RefCounted

## 구조 캡슐을 끌고 깨는 해법(구조 칸마다 하나, 테서랙트 칸 83·88은 본 맵 2 입력). 저장된 기본·별 해법과 따로다.
## 읽는 곳: ReplayRunner(`<id> RESCUE` 줄), FlowRunner(rescue 검사), tools/reel/SolutionReel.gd(해답 영상).
const RUNS := {
	"stage71": {"launch": 30, "thrust": [86, 126]},
	"stage73": {"launch": 300, "thrust": [304, 328]},
	"stage75": {"launch": 210, "thrust": [210, 245]},
	"stage80": {"launch": 80, "thrust": [80, 111]},
	"stage83": {"launch": 60, "thrust": [240, 271]},
	"stage88": {"launch": 240, "thrust": [258, 304]},
	"stage96": {"launch": 40, "thrust": [254, 276]},
	"stage103": {"launch": 176, "thrust": [259, 283]},
	"stage112": {"launch": 48, "thrust": [130, 146, 206, 216]},
	"stage121": {"launch": 170, "thrust": [196, 220, 390, 420]},
	"stage128": {"launch": 112, "thrust": [216, 250, 264, 299]},
	"stage138": {"launch": 1692, "thrust": [1733, 1756, 1801, 1826]},
}
