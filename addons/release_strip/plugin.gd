@tool
extends EditorPlugin

## Registers the export plugin that keeps dev tools out of release builds
## (2026-12-14 INBOX, docs/tasks/INBOX-release-strip.md).

const ExportStrip := preload("res://addons/release_strip/export_plugin.gd")

var _export_plugin: EditorExportPlugin


func _enter_tree() -> void:
	_export_plugin = ExportStrip.new()
	add_export_plugin(_export_plugin)


func _exit_tree() -> void:
	if _export_plugin != null:
		remove_export_plugin(_export_plugin)
	_export_plugin = null
