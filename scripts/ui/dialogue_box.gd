extends Control
## Shows conversations from the Dialogue autoload. E, Space, Enter or a click goes on;
## 1-3 (or up/down + E) picks an answer.

@export var hud: Hud
@onready var _name: Label = %Speaker
@onready var _text: Label = %Line
@onready var _choices: VBoxContainer = %Choices
@onready var _hint: Label = %Hint
var _letters := 0.0
var _selected := 0
var _step := {}
var _shown_at := 0
var _people := {}


func _ready() -> void:
	hide()
	_people = (load("res://content/characters.json") as JSON).data
	Dialogue.line_shown.connect(_on_line)
	Dialogue.choices_shown.connect(_on_choices)
	Dialogue.finished.connect(func(_id: String) -> void: hide())


func _on_line(step: Dictionary) -> void:
	_step = step
	hud.hide_message()
	show()
	_clear_choices()
	_shown_at = Time.get_ticks_msec()
	var who: Dictionary = _people[step["who"]]
	_name.text = Dialogue.text(who["name"])
	_name.add_theme_color_override("font_color", Color(who["color"]))
	_text.text = Dialogue.text(step)
	_letters = 0.0
	_text.visible_characters = 0
	_hint.text = "[E]"
	for person: Character in get_tree().get_nodes_in_group("characters"):
		if person.id == step["who"]:
			person.speak(_text.text)
			person.face(step.get("face", ""))
			if step.has("anim"):
				person.play(step["anim"])
		else:
			person.hush()


func _on_choices(options: Array) -> void:
	show()
	_text.visible_characters = -1
	_clear_choices()
	_hint.text = "[1–%d]" % options.size()
	_shown_at = Time.get_ticks_msec()
	for i in options.size():
		var row := Button.new()
		row.focus_mode = Control.FOCUS_NONE
		row.alignment = HORIZONTAL_ALIGNMENT_LEFT
		row.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		row.text = "%d   %s" % [i + 1, Dialogue.text(options[i])]
		row.add_theme_font_size_override("font_size", 20)
		row.pressed.connect(Dialogue.choose.bind(i))
		_choices.add_child(row)
	_select(0)


func _clear_choices() -> void:
	for row in _choices.get_children():
		_choices.remove_child(row)
		row.queue_free()


func _select(index: int) -> void:
	_selected = posmod(index, _choices.get_child_count())
	for i in _choices.get_child_count():
		_choices.get_child(i).modulate = Color(1, 0.86, 0.5) if i == _selected else Color(0.85, 0.85, 0.82)


func _process(delta: float) -> void:
	if visible and _text.visible_characters >= 0:
		_letters += delta * 48.0
		_text.visible_characters = int(_letters)
		if _letters >= _text.text.length():
			_text.visible_characters = -1


func _input(event: InputEvent) -> void:
	if not visible or not Dialogue.active or hud.menu_open():
		return
	var click := event as InputEventMouseButton
	var go: bool = event.is_action_pressed("interact") or event.is_action_pressed("jump") or event.is_action_pressed("ui_accept") or (click != null and click.pressed and click.button_index == MOUSE_BUTTON_LEFT)
	if not Dialogue.options.is_empty():
		var key := event as InputEventKey
		if key and key.pressed and not key.echo and key.physical_keycode >= KEY_1 and key.physical_keycode <= KEY_9:
			Dialogue.choose(key.physical_keycode - KEY_1)
		elif event.is_action_pressed("move_forward"):
			_select(_selected - 1)
		elif event.is_action_pressed("move_back"):
			_select(_selected + 1)
		elif go and Time.get_ticks_msec() - _shown_at > 350:   # do not pick by accident while skipping text
			Dialogue.choose(_selected)
		else:
			return
	elif go:
		if _text.visible_characters >= 0:
			_text.visible_characters = -1
		else:
			Dialogue.advance()
	else:
		return
	get_viewport().set_input_as_handled()
