@tool
extends EditorExportPlugin

## Export-time only. project.godot on disk is never changed:
## - _export_begin hides the MCP game-helper autoload in memory, so the exported
##   project.binary has no _mcp_game_helper (its script is not in the pck).
## - _export_file skips every file of the dev-only addons.
## - _export_end puts the autoload back (same value, order, basic flag).

const AUTOLOAD_KEY := "autoload/_mcp_game_helper"
const DEV_DIRS: PackedStringArray = [
	"res://addons/godot_ai/",
	"res://addons/loop_sync/",
	"res://addons/release_strip/",
]

var _saved_value: Variant = null
var _saved_order := -1


func _get_name() -> String:
	return "GravitaReleaseStrip"


func _export_begin(_features: PackedStringArray, _is_debug: bool, _path: String, _flags: int) -> void:
	_saved_value = null
	if ProjectSettings.has_setting(AUTOLOAD_KEY):
		_saved_value = ProjectSettings.get_setting(AUTOLOAD_KEY)
		_saved_order = ProjectSettings.get_order(AUTOLOAD_KEY)
		ProjectSettings.clear(AUTOLOAD_KEY)


func _export_file(path: String, _type: String, _features: PackedStringArray) -> void:
	for dir in DEV_DIRS:
		if path.begins_with(dir):
			skip()
			return


func _export_end() -> void:
	if _saved_value == null:
		return
	ProjectSettings.set_setting(AUTOLOAD_KEY, _saved_value)
	ProjectSettings.set_initial_value(AUTOLOAD_KEY, "")
	ProjectSettings.set_as_basic(AUTOLOAD_KEY, true)
	if _saved_order >= 0:
		ProjectSettings.set_order(AUTOLOAD_KEY, _saved_order)
	_saved_value = null
