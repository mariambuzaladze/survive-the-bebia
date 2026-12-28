extends Node
## Autoload "Game": everything the story remembers. Scripts and dialogue read and write
## `flags` by name, e.g. Game.set_flag("helped_eteri"). Saved at the start of every chapter.

signal flag_changed(flag: String)
signal objective_changed(key: String)

const SAVE_PATH := "user://day1.json"

var flags := {}
var chapter := ""
var minutes := 11.0 * 60 + 40      ## time of day, minutes after midnight
var objective := ""
var autosave := true


func set_flag(flag: String, value: Variant = true) -> void:
	flags[flag] = value
	flag_changed.emit(flag)


func add(flag: String, amount := 1) -> void:
	set_flag(flag, int(flags.get(flag, 0)) + amount)


func count(flag: String) -> int:
	return int(flags.get(flag, 0))


## Conditions used in the dialogue files: "ate", "!ate", "ate & !late", "asked >= 2"
func check(condition: String) -> bool:
	for part in condition.split("&", false):
		var c := part.strip_edges()
		if c.contains(">="):
			var pair := c.split(">=")
			if count(pair[0].strip_edges()) < int(pair[1]):
				return false
		elif c.begins_with("!"):
			if flags.get(c.substr(1).strip_edges(), false):
				return false
		elif not flags.get(c, false):
			return false
	return true


func set_objective(key: String) -> void:
	if key != objective:
		objective = key
		objective_changed.emit(key)


func clock() -> String:
	return "%d:%02d" % [int(minutes) / 60, int(minutes) % 60]


func reset() -> void:
	flags = {}
	chapter = ""
	objective = ""
	minutes = 11.0 * 60 + 40


func save_game() -> void:
	if not autosave:
		return
	var file := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if file:
		file.store_string(JSON.stringify({"version": 1, "chapter": chapter, "flags": flags, "minutes": minutes}))
		file.close()
		_store()


func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)


func load_game() -> bool:
	if not has_save():
		return false
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(SAVE_PATH))
	if not data is Dictionary or data.get("version") != 1:
		return false
	flags = data["flags"]
	chapter = data["chapter"]
	minutes = data["minutes"]
	return true


func delete_save() -> void:
	if has_save():
		DirAccess.remove_absolute(SAVE_PATH)
		_store()


## Browsers keep files in memory first; this stores them for real (takes about 3 seconds).
func _store() -> void:
	if OS.has_feature("web"):
		JavaScriptBridge.force_fs_sync()
