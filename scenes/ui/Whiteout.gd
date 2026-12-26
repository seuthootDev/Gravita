extends CanvasLayer

## T161a 흰 번짐(그림만, 물리 무관): StageBase가 target(0~1)을 정하고 여기서 화면 전체 흰 막의 α를 따라가게 한다.
## 피날레 중 = Goal 거리로 바로 따라감, 실패 = 천천히 0으로 되돌림, WIN = 1. TC 엔딩 크레딧이 이 층을 이어받는다.

const BACK_RATE := 1.5  # 실패 뒤 되돌림(α/초)

var target := 0.0
var alpha := 0.0
var _rect: ColorRect


func _ready() -> void:
	layer = 90
	_rect = ColorRect.new()
	_rect.color = Color(1, 1, 1, 0)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(_rect)


func _process(delta: float) -> void:
	if target >= alpha:
		alpha = target
	else:
		alpha = maxf(target, alpha - BACK_RATE * delta)
	_rect.color.a = alpha
