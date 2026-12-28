class_name Hud
extends CanvasLayer
## Crosshair, prompts, messages, objective and clock, phone signal, menu and end-of-day card.
## Conversations have their own script: ui/dialogue_box.gd.

signal play_pressed(continue_game: bool)

@export var player: Player
@export var interactor: Interactor
@onready var _crosshair: Control = %Crosshair
@onready var _prompt: Label = %Prompt
@onready var _message: Label = %Message
@onready var _menu: Control = %Menu
var story_enabled := true           ## ?free=1 turns the story off (used by the older tests)
var day_ended := false
var seat_action := ""               ## what E does while you sit at the table, wherever you look
var _tween: Tween
var _started := false
var _sounds: AudioStreamPlayer


func _ready() -> void:
	process_mode = PROCESS_MODE_ALWAYS
	add_to_group("hud")
	interactor.focus_changed.connect(_on_focus_changed)
	%Play.pressed.connect(_start.bind(true))
	%NewDay.pressed.connect(_start.bind(false))
	%Language.pressed.connect(_switch_language)
	%Again.pressed.connect(_restart)
	Game.objective_changed.connect(_on_objective_changed)
	_sounds = AudioStreamPlayer.new()
	_sounds.volume_db = -8.0
	add_child(_sounds)
	_on_focus_changed(null)
	_message.modulate.a = 0.0
	%Objective.hide()
	%SignalBox.hide()
	%DayEnd.hide()
	%Fade.color.a = 0.0
	_show_menu()
	get_tree().paused = true


func _show_menu() -> void:
	_menu.show()
	var saved := Game.has_save() and not _started
	%Play.text = "RESUME" if _started else ("CONTINUE" if saved else "PLAY")
	%NewDay.visible = saved


func _start(keep_save: bool) -> void:
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	_menu.hide()
	get_tree().paused = false
	player.controls_enabled = true
	if not _started:
		_started = true
		play_pressed.emit(keep_save)


func _pause() -> void:
	remove_meta("was_locked")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	player.controls_enabled = false
	get_tree().paused = true
	_show_menu()


func _restart() -> void:
	Game.delete_save()
	Game.reset()
	get_tree().paused = false
	get_tree().reload_current_scene()


func menu_open() -> bool:
	return _menu.visible or day_ended


func _process(_delta: float) -> void:
	%Clock.text = tr("DAY_ONE") + "   " + Game.clock()
	# In a browser, Esc releases the mouse without telling the game.
	if player.controls_enabled and OS.has_feature("web") and not has_meta("no_lock"):
		if Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			set_meta("was_locked", true)
		elif has_meta("was_locked"):
			_pause()


func _input(event: InputEvent) -> void:
	# Browsers refuse to lock the mouse again right after Esc; the next click tries once more.
	if event is InputEventMouseButton and event.pressed and player.controls_enabled and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause") and player.controls_enabled:
		_pause()


func _switch_language() -> void:
	TranslationServer.set_locale("en" if TranslationServer.get_locale().begins_with("ka") else "ka")
	_on_focus_changed(interactor.current)


func _on_focus_changed(target: Interactable) -> void:
	var key := seat_action if seat_action != "" else (target.prompt_key if target else "")
	_prompt.visible = key != ""
	_crosshair.modulate.a = 1.0 if target else 0.45
	_prompt.text = "[E]  " + tr(key)


func set_seat_action(key: String) -> void:
	seat_action = key
	_on_focus_changed(interactor.current)


func _on_objective_changed(key: String) -> void:
	%Objective.visible = key != ""
	%ObjectiveText.text = key
	if key != "":
		sound("objective")
		%Objective.modulate = Color(1.6, 1.4, 1.0)
		create_tween().tween_property(%Objective, "modulate", Color.WHITE, 1.4)


func show_message(key: String) -> void:
	_show_text(tr(key))


## Somebody says something in passing.
func show_line(step: Dictionary) -> void:
	if step.is_empty():
		return
	for who: Character in get_tree().get_nodes_in_group("characters"):
		if who.id == step["who"]:
			who.speak(Dialogue.text(step))
			_show_text(who.display_name() + ":  " + Dialogue.text(step))


func _show_text(text: String) -> void:
	_message.text = text
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(_message, "modulate:a", 1.0, 0.25)
	_tween.tween_interval(2.0 + text.length() * 0.05)
	_tween.tween_property(_message, "modulate:a", 0.0, 0.8)


func hide_message() -> void:
	if _tween:
		_tween.kill()
	_message.modulate.a = 0.0


func sound(file: String) -> void:
	var path := "res://assets/audio/%s" % file
	_sounds.stream = load(path + (".ogg" if ResourceLoader.exists(path + ".ogg") else ".wav"))
	_sounds.play()


func show_phone(value: bool) -> void:
	player.camera.get_node("Phone").visible = value


## strength 0..100, or -1 to hide the bar
func show_signal(strength: float, in_place: bool) -> void:
	%SignalBox.visible = strength >= 0.0
	%SignalBar.value = strength
	%SignalText.text = tr("SIGNAL_LOADING") % int(strength) if in_place else tr("SIGNAL_LOST")


func fade(dark: bool, time := 1.0) -> void:
	var t := create_tween()
	t.tween_property(%Fade, "color:a", 1.0 if dark else 0.0, time)
	await t.finished


func show_day_end() -> void:
	day_ended = true
	%Objective.hide()
	%DayEnd.show()
	%DayEnd.modulate.a = 0.0
	var rows := [[tr("END_FOOD"), str(Game.count("bites"))], [tr("END_QUESTIONS"), str(Game.count("questions"))],
		[tr("END_SWEATERS"), str(Game.count("sweaters_offered"))], [tr("END_HELPED"), tr("YES") if Game.check("helped_eteri") else tr("NOT_YET")],
		[tr("END_WEDDING"), tr("END_300") if Game.check("rumour_wedding") else "0"]]
	%Stats.text = "\n".join(rows.map(func(r: Array) -> String: return r[0] + ":  " + r[1]))
	create_tween().tween_property(%DayEnd, "modulate:a", 1.0, 1.2)
	player.controls_enabled = false
	remove_meta("was_locked")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
