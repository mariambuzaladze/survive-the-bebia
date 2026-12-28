extends Node
## Autoload "Dialogue": plays the conversations written in content/dialogue/*.json.
## `await Dialogue.play("welcome")` returns when the conversation is over.
## A conversation is a list of steps, run from top to bottom:
##   {"who": "bebia", "ka": "...", "en": "...", "anim": "scold", "face": "stern"}
##   {"choices": [{"ka": "...", "en": "...", "set": ["flag"], "then": [steps]}]}
##   {"if": "flag & !other", "then": [steps], "else": [steps]}
##   {"set": ["flag", "counter+1"]}
## A line or choice may also carry its own "if".

signal line_shown(step: Dictionary)
signal choices_shown(options: Array)
signal finished(id: String)
signal _advanced
signal _chosen(index: int)

var conversations := {}
var barks := {}                    ## short remarks said while you walk around
var active := false
var current_id := ""
var options: Array = []            ## the choices on screen right now
var _bark_index := {}


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	for file in ResourceLoader.list_directory("res://content/dialogue"):
		if file.ends_with(".json"):
			var data: Dictionary = (load("res://content/dialogue/" + file) as JSON).data
			conversations.merge(data.get("conversations", {}), true)
			barks.merge(data.get("barks", {}), true)


func text(step: Dictionary) -> String:
	var lang := "ka" if TranslationServer.get_locale().begins_with("ka") else "en"
	return step.get(lang, step.get("en", ""))


func play(id: String) -> void:
	if active or not conversations.has(id):
		if not conversations.has(id):
			push_error("No conversation called " + id)
		return
	active = true
	current_id = id
	await _run(conversations[id])
	active = false
	options = []
	finished.emit(id)


## The next remark from a list, skipping the ones whose condition is false.
func next_bark(list: String) -> Dictionary:
	var all: Array = barks.get(list, []).filter(func(b: Dictionary) -> bool: return Game.check(b.get("if", "")))
	if all.is_empty():
		return {}
	var i := int(_bark_index.get(list, 0))
	_bark_index[list] = i + 1
	return all[i % all.size()]


func advance() -> void:
	_advanced.emit()


func choose(index: int) -> void:
	if index >= 0 and index < options.size():
		_chosen.emit(index)


func _run(steps: Array) -> void:
	for step: Dictionary in steps:
		var is_branch := step.has("then") or step.has("else")
		var passes := Game.check(step.get("if", ""))
		if is_branch:
			await _run(step.get("then", []) if passes else step.get("else", []))
			continue
		if not passes:
			continue
		if step.has("who"):
			line_shown.emit(step)
			await _advanced
		_apply(step)
		if step.has("choices"):
			options = step["choices"].filter(func(c: Dictionary) -> bool: return Game.check(c.get("if", "")))
			choices_shown.emit(options)
			var choice: Dictionary = options[await _chosen]
			options = []
			_apply(choice)
			await _run(choice.get("then", []))


func _apply(step: Dictionary) -> void:
	for f: String in step.get("set", []):
		if f.contains("+"):
			Game.add(f.get_slice("+", 0), int(f.get_slice("+", 1)))
		else:
			Game.set_flag(f)
