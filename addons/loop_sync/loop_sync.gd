@tool
extends EditorPlugin

## Loop Sync — keeps the Godot editor in sync with files that the headless dev loop
## edits on disk, so nobody has to sit at the PC.
##
## Why: when a scene is changed on disk while it is open, the editor keeps the stale
## copy in memory and shows "Files have been modified outside Godot". If that is ignored,
## the next save / project_run autosave writes the stale copy back over the loop's work.
##
## 1. Polls open scenes' modified time; reloads a scene from disk when it changed.
## 2. If the "modified outside Godot" dialog still appears, presses "Reload from disk".
## 3. Turns on auto-reload of externally changed scripts.

const POLL_SEC := 1.0
const DIALOG_TITLE_HINT := "modified outside"
const RELOAD_BUTTON_TEXT := "Reload from disk"

var _mtimes := {}
var _elapsed := 0.0
var _dialogs: Array[AcceptDialog] = []


func _enter_tree() -> void:
	var es := EditorInterface.get_editor_settings()
	es.set_setting("text_editor/behavior/files/auto_reload_scripts_on_external_change", true)
	scene_saved.connect(_on_scene_saved)
	_snapshot_open_scenes()
	_collect_dialogs.call_deferred()
	set_process(true)
	print("[loop_sync] active")


func _exit_tree() -> void:
	if scene_saved.is_connected(_on_scene_saved):
		scene_saved.disconnect(_on_scene_saved)


func _process(delta: float) -> void:
	_elapsed += delta
	if _elapsed < POLL_SEC:
		return
	_elapsed = 0.0
	_auto_confirm_dialog()
	_reload_changed_scenes()


func _on_scene_saved(path: String) -> void:
	# Our own saves are not external changes.
	if FileAccess.file_exists(path):
		_mtimes[path] = FileAccess.get_modified_time(path)


func _snapshot_open_scenes() -> void:
	for path in EditorInterface.get_open_scenes():
		if FileAccess.file_exists(path):
			_mtimes[path] = FileAccess.get_modified_time(path)


func _reload_changed_scenes() -> void:
	var open := EditorInterface.get_open_scenes()
	for path in open:
		if not FileAccess.file_exists(path):
			continue
		var m := FileAccess.get_modified_time(path)
		if not _mtimes.has(path):
			_mtimes[path] = m
			continue
		if m != _mtimes[path]:
			_mtimes[path] = m
			print("[loop_sync] reload changed scene: ", path)
			EditorInterface.reload_scene_from_path(path)
	for key in _mtimes.keys():
		if not open.has(key):
			_mtimes.erase(key)


func _collect_dialogs() -> void:
	_dialogs.clear()
	var root := EditorInterface.get_base_control()
	for n in root.find_children("*", "AcceptDialog", true, false):
		_dialogs.append(n as AcceptDialog)


func _auto_confirm_dialog() -> void:
	for d in _dialogs:
		if not is_instance_valid(d) or not d.visible:
			continue
		if d.title.findn(DIALOG_TITLE_HINT) == -1:
			continue
		for b in d.find_children("*", "Button", true, false):
			if (b as Button).text == RELOAD_BUTTON_TEXT:
				print("[loop_sync] auto-pressed: ", RELOAD_BUTTON_TEXT)
				(b as Button).pressed.emit()
				_snapshot_open_scenes()
				return
