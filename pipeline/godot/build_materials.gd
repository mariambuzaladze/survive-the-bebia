extends SceneTree
## Creates the shared materials in assets/materials. Afterwards edit the .tres files in Godot.
const T := "res://assets/textures/"
const O := "res://assets/materials/"
func std(name: String, tex := "", scale := 0.5, color := Color.WHITE, rough := 0.9, normal := true, extra := {}) -> void:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.albedo_color = color
	m.roughness = rough
	m.metallic_specular = 0.3
	m.uv1_scale = Vector3(scale, scale, scale)
	if tex != "":
		var ext := ".jpg" if ResourceLoader.exists(T + tex + ".jpg") else ".png"
		m.albedo_texture = load(T + tex + ext)
		if normal and ResourceLoader.exists(T + tex + "_n.jpg"):
			m.normal_enabled = true; m.normal_texture = load(T + tex + "_n.jpg")
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	for k in extra: m.set(k, extra[k])
	ResourceSaver.save(m, O + name + ".tres")
func leaf(name: String, tex: String, p := {}) -> void:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/foliage.gdshader")
	m.set_shader_parameter("albedo_tex", load("res://assets/foliage/%s.png" % tex))
	for k in p: m.set_shader_parameter(k, p[k])
	ResourceSaver.save(m, O + name + ".tres")
func _init() -> void:
	DirAccess.make_dir_recursive_absolute(O)
	std("stone", "stone", 0.45, Color(1.25, 1.2, 1.15)); std("stone_dressed", "concrete", 0.8, Color(1.9, 1.75, 1.5)); std("stone_flat", "stone_grey", 0.12, Color(0.85, 0.82, 0.76))
	std("plaster", "plaster", 0.35, Color(1.2, 1.1, 0.85)); std("plaster_in", "plaster", 0.4, Color(1.22, 1.2, 1.04)); std("plaster_ochre", "plaster_yellow", 0.3, Color(1.15, 1.1, 1.0)); std("plaster_white", "plaster_worn", 0.3)
	std("concrete", "concrete", 0.5, Color(2.2, 2.1, 1.95)); std("brick", "stone", 0.9, Color(0.85, 0.5, 0.38)); std("clay", "plaster_yellow", 0.6, Color(1.0, 0.68, 0.45)); std("soil", "ground_soil", 0.6, Color(0.95, 0.72, 0.55))
	std("roof_tin", "roof_tin", 0.4, Color(0.95, 0.82, 0.76), 0.55); std("roof_corrugated", "roof_corrugated", 0.5, Color(1, 1, 1), 0.6); std("zinc", "", 1, Color(0.55, 0.57, 0.58), 0.45, false, {"metallic": 0.4}); std("iron", "", 1, Color(0.1, 0.1, 0.1), 0.6); std("soot", "", 1, Color(0.03, 0.028, 0.026), 1.0); std("brass", "", 1, Color(0.62, 0.45, 0.18), 0.4, false, {"metallic": 0.5})
	std("beam", "wood_brown", 0.9, Color(0.62, 0.5, 0.4)); std("deck", "wood_brown", 0.6, Color(0.8, 0.72, 0.62)); std("floor_wood", "wood_floor", 0.45, Color(1.0, 0.85, 0.72), 0.65); std("planks_ceiling", "wood_brown", 0.5, Color(0.82, 0.74, 0.62)); std("fence_wood", "wood_boards", 0.5, Color(2.0, 1.85, 1.65))
	std("paint_blue", "wood_blue", 0.7, Color(1.05, 1.25, 1.2), 0.7); std("paint_white", "wood_painted", 0.6, Color(1.75, 1.72, 1.6), 0.75); std("door_green", "wood_painted", 0.8, Color(0.62, 0.85, 0.62), 0.75); std("gate_green", "wood_painted", 0.35, Color(0.42, 0.72, 0.55), 0.55, false)
	std("worktop", "wood_floor", 0.7, Color(0.9, 0.75, 0.6), 0.6); std("cabinet", "wood_painted", 0.5, Color(1.35, 1.5, 1.3), 0.6); std("enamel_white", "", 1, Color(0.86, 0.85, 0.8), 0.3); std("sink_in", "", 1, Color(0.6, 0.6, 0.57), 0.35); std("log_end", "wood_brown", 1.0, Color(1.1, 0.95, 0.75)); std("bark", "bark", 0.7, Color(0.8, 0.75, 0.7)); std("bark_pine", "bark_pine", 0.6, Color(0.9, 0.78, 0.7))
	std("corn", "", 1, Color(0.86, 0.56, 0.1), 0.6); std("pepper", "", 1, Color(0.62, 0.035, 0.02), 0.4); std("grape", "", 1, Color(0.10, 0.035, 0.12), 0.35); std("plum", "", 1, Color(0.16, 0.05, 0.2), 0.5); std("apple", "", 1, Color(0.6, 0.12, 0.05), 0.45); std("rope", "", 1, Color(0.6, 0.52, 0.38))
	std("churchkhela", "", 1, Color(0.2, 0.045, 0.035), 0.45); std("churchkhela_light", "", 1, Color(0.55, 0.3, 0.1), 0.45); std("shade_green", "", 1, Color(0.06, 0.25, 0.16), 0.35, false, {"cull_mode": BaseMaterial3D.CULL_DISABLED})
	std("bulb", "", 1, Color(1, 0.9, 0.7), 0.4, false, {"emission_enabled": true, "emission": Color(1, 0.75, 0.42), "emission_energy_multiplier": 1.6}); std("water", "", 1, Color(0.16, 0.24, 0.25), 0.08)
	for j in {"jar_tkemali": Color(0.5, 0.12, 0.05), "jar_compote": Color(0.7, 0.2, 0.13), "jar_pickle": Color(0.36, 0.42, 0.12), "jar_honey": Color(0.8, 0.45, 0.08), "jar_ajika": Color(0.55, 0.06, 0.03)}.keys(): pass
	std("jar_tkemali", "", 1, Color(0.46, 0.1, 0.05), 0.12); std("jar_compote", "", 1, Color(0.68, 0.22, 0.14), 0.12); std("jar_pickle", "", 1, Color(0.36, 0.42, 0.13), 0.12); std("jar_honey", "", 1, Color(0.8, 0.45, 0.08), 0.12); std("jar_ajika", "", 1, Color(0.5, 0.05, 0.03), 0.12); std("jar_lid", "", 1, Color(0.7, 0.62, 0.4), 0.4)
	std("oilcloth", "oilcloth", 1.6, Color(0.9, 0.9, 0.88), 0.35); std("kilim", "kilim", 1.0); std("carpet", "carpet", 1.0); std("tiles", "tiles", 1.8, Color.WHITE, 0.3); std("lace", "lace", 2.0, Color(1, 1, 1), 0.95, false, {"transparency": BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR, "alpha_scissor_threshold": 0.3, "backlight_enabled": true, "backlight": Color(0.6, 0.58, 0.5)}); std("lace_solid", "", 1, Color(0.85, 0.82, 0.72)); std("radio_cloth", "", 1, Color(0.35, 0.25, 0.14))
	std("sheet", "", 1, Color(0.9, 0.9, 0.88), 0.95, false, {"backlight_enabled": true, "backlight": Color(0.4, 0.4, 0.38)}); std("sheet_flower", "flower_cloth", 1.0); std("towel", "flower_cloth", 1.5, Color(0.6, 0.78, 0.85)); std("sweater", "knit", 2.0, Color(1.25, 1.25, 1.25)); std("khachapuri", "khachapuri", 2.2, Color(1.1, 1.05, 1.0), 0.6); std("icon", "icon", 1.0, Color.WHITE, 0.5)
	std("trim_white", "plaster", 0.5, Color(1.4, 1.36, 1.22), 0.55); std("furniture_wood", "wood_floor", 0.19, Color(0.62, 0.42, 0.32), 0.4); std("piano_black", "", 1, Color(0.02, 0.018, 0.016), 0.25); std("paper", "", 1, Color(0.8, 0.76, 0.64)); std("photos", "photos", 1.0, Color.WHITE, 0.4); std("sofa_cloth", "knit", 1.4, Color(0.62, 1.15, 0.75)); std("blanket", "knit", 1.2, Color(0.75, 1.35, 2.0)); std("vase_blue", "", 1, Color(0.08, 0.17, 0.38), 0.15)
	std("shade_cream", "", 1, Color(0.85, 0.7, 0.48), 0.8, false, {"cull_mode": BaseMaterial3D.CULL_DISABLED, "emission_enabled": true, "emission": Color(0.75, 0.48, 0.22), "emission_energy_multiplier": 0.35}); std("bed_metal", "", 1, Color(0.62, 0.64, 0.64), 0.3, false, {"metallic": 0.4}); std("suitcase", "", 1, Color(0.27, 0.13, 0.06), 0.55); std("backpack", "knit", 3.0, Color(0.35, 0.75, 1.0)); std("crystal", "", 1, Color(0.8, 0.88, 0.92), 0.05, false, {"metallic_specular": 0.9})
	std("burlap", "knit", 3.0, Color(0.85, 1.9, 1.35)); std("flour_sack", "", 1, Color(0.78, 0.75, 0.67)); std("potato", "", 1, Color(0.5, 0.36, 0.2)); std("garlic", "", 1, Color(0.84, 0.8, 0.7), 0.6); std("onion", "", 1, Color(0.62, 0.32, 0.1), 0.5); std("wine_glass", "", 1, Color(0.09, 0.03, 0.03), 0.06, false, {"metallic_specular": 0.8})
	std("plaster_pink", "plaster", 0.35, Color(1.25, 0.88, 0.76)); std("plaster_green", "plaster", 0.35, Color(0.86, 1.1, 0.9)); std("plaster_blue", "plaster", 0.35, Color(0.78, 1.0, 1.18)); std("block", "concrete", 0.7, Color(1.7, 1.68, 1.6)); std("roof_green", "roof_tin", 0.4, Color(0.3, 0.85, 0.7), 0.6); std("gas_pipe", "", 1, Color(0.8, 0.55, 0.06), 0.5); std("paint_brown", "wood_painted", 0.7, Color(0.72, 0.5, 0.36), 0.7); std("gate_blue", "wood_painted", 0.35, Color(0.45, 0.7, 0.95), 0.55, false)
	std("car_paint", "", 1, Color(0.72, 0.68, 0.55), 0.3, false, {"metallic_specular": 0.6}); std("rubber", "", 1, Color(0.035, 0.035, 0.035), 0.9); std("hay", "wood_brown", 1.5, Color(1.12, 0.95, 0.55), 1.0); std("hive_blue", "wood_painted", 1, Color(0.7, 1.1, 1.5)); std("hive_yellow", "wood_painted", 1, Color(1.8, 1.4, 0.5))
	std("glass_dark", "", 1, Color(0.05, 0.07, 0.08), 0.08, false, {"metallic_specular": 0.7}); std("glass_curtain", "window_curtain", 1, Color(0.8, 0.8, 0.8), 0.12, false, {"metallic_specular": 0.6})
	std("glass_clear", "", 1, Color(0.7, 0.85, 0.9, 0.13), 0.05, false, {"transparency": BaseMaterial3D.TRANSPARENCY_ALPHA, "cull_mode": BaseMaterial3D.CULL_DISABLED, "metallic_specular": 0.7})
	leaf("leaf_broad", "branch_broad", {"sway": 0.05, "sway_height": 5.0, "brightness": 0.85, "glow_through": 0.4, "tint": Color(0.95, 0.92, 0.85)}); leaf("leaf_pine", "branch_pine", {"sway": 0.12, "sway_height": 12.0, "brightness": 0.95, "tint": Color(1.0, 0.95, 0.7)}); leaf("leaf_vine", "vine", {"sway": 0.025, "sway_height": 2.5, "brightness": 0.72, "glow_through": 0.6, "tint": Color(0.98, 0.93, 0.8)})
	leaf("leaf_grass", "grass", {"sway": 0.05, "sway_height": 0.5, "ground_shade": 0.55, "brightness": 0.78, "tint": Color(0.96, 1.0, 0.62)}); leaf("leaf_grass_flowers", "grass_flowers", {"sway": 0.06, "sway_height": 0.6, "ground_shade": 0.55, "brightness": 0.85, "tint": Color(0.98, 1.0, 0.72)}); leaf("leaf_marigold", "marigold", {"sway": 0.02, "sway_height": 0.5, "ground_shade": 0.7})
	leaf("leaf_tomato", "tomato", {"sway": 0.02, "sway_height": 1.2, "ground_shade": 0.5, "brightness": 0.75}); leaf("leaf_corn", "corn_plant", {"sway": 0.08, "sway_height": 2.0, "ground_shade": 0.5, "brightness": 0.6, "tint": Color(1.0, 0.95, 0.75)}); leaf("leaf_greens", "greens", {"sway": 0.01, "ground_shade": 0.7, "tex_size": 256.0})
	leaf("far_pine_a", "pine_far_a", {"sway": 0.0, "brightness": 0.62, "tint": Color(1.0, 0.98, 0.72), "cutoff": 0.35}); leaf("far_pine_b", "pine_far_b", {"sway": 0.0, "brightness": 0.52, "tint": Color(1.0, 0.95, 0.72), "cutoff": 0.35}); leaf("far_tree", "tree_far", {"sway": 0.0, "brightness": 0.75, "tint": Color(1.0, 0.95, 0.75), "cutoff": 0.35})
	var t := ShaderMaterial.new(); t.shader = load("res://shaders/terrain.gdshader")
	for k in ["grass", "dirt", "gravel", "soil"]: t.set_shader_parameter(k + "_tex", load(T + "ground_%s.jpg" % k))
	t.set_shader_parameter("dirt_tint", Vector3(0.95, 0.98, 1.25)); t.set_shader_parameter("gravel_tint", Vector3(1.55, 1.6, 1.65))
	ResourceSaver.save(t, O + "terrain.tres")
	var f := FontVariation.new(); f.base_font = load("res://assets/fonts/NotoSansGeorgian.ttf"); ResourceSaver.save(f, "res://assets/fonts/ui_font.tres")
	print("materials ok"); # --- people
	var D := BaseMaterial3D.CULL_DISABLED
	for w in ["bebia", "tsiala", "eteri", "nodari"]: std("skin_" + w, "characters/skin_" + w, 1, {"bebia": Color(0.72, 0.66, 0.64), "tsiala": Color(0.76, 0.69, 0.66), "eteri": Color(0.75, 0.68, 0.64), "nodari": Color(0.72, 0.66, 0.63)}[w], 0.62, false, {"rim_enabled": true, "rim": 0.08, "rim_tint": 0.8})
	std("eyes", "characters/eye_brown", 1, Color(0.9, 0.92, 0.92), 0.12, false, {"metallic_specular": 0.6}); std("plain", "", 1, Color.WHITE, 0.6, false, {"cull_mode": D}); std("teeth", "", 1, Color(0.86, 0.82, 0.74), 0.4, false); std("tongue_red", "", 1, Color(0.6, 0.25, 0.24), 0.5, false); std("lash", "", 1, Color(0.12, 0.08, 0.06), 0.9, false, {"cull_mode": D})
	var card := {"transparency": BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR, "alpha_scissor_threshold": 0.35, "cull_mode": D}
	std("brow_grey", "characters/brow_a", 1, Color(2.6, 2.5, 2.4), 0.95, false, card); std("brow_dark", "characters/brow_a", 1, Color(0.9, 0.7, 0.6), 0.95, false, card)
	std("hair_red", "characters/hair_short", 1, Color(0.62, 0.36, 0.33), 0.8, false, card); std("hair_brown", "hair_strands", 1, Color(0.4, 0.25, 0.17), 0.7, false, {"cull_mode": D}); std("hair_grey_card", "characters/hair_man", 1, Color(2.8, 2.75, 2.7), 0.85, false, card); std("hair_grey", "hair_strands", 1, Color(0.5, 0.49, 0.47), 0.9, false)
	std("glasses_frame", "", 1, Color(0.16, 0.07, 0.05), 0.35, false, {"cull_mode": D}); std("cap_wool", "", 1, Color(0.3, 0.29, 0.27), 1.0, false, {"cull_mode": D}); std("suit_nodari", "characters/suit_nodari", 1, Color(0.92, 0.85, 0.75), 0.95, false, {"cull_mode": D}); std("shoes_black", "characters/shoes", 1, Color(0.8, 0.8, 0.8), 0.5, false)
	for k in [["cardigan", Color(0.36, 0.2, 0.21)], ["jumper_teal", Color(0.24, 0.36, 0.36)], ["vest_wool", Color(0.36, 0.31, 0.24)], ["stocking", Color(0.34, 0.28, 0.25)]]: std(k[0], "knit_plain", 6.0 if k[0] != "stocking" else 9.0, k[1], 1.0, false, {"cull_mode": D})
	std("skirt_dark", "", 1, Color(0.13, 0.12, 0.15), 1.0, false, {"cull_mode": D}); std("skirt_check", "oilcloth", 1.2, Color(0.3, 0.28, 0.3), 1.0, false, {"cull_mode": D}); std("apron_cloth", "apron", 1.3, Color(0.6, 0.6, 0.63), 0.95, false, {"cull_mode": D}); std("apron_pocket", "apron", 1.7, Color(0.52, 0.53, 0.58), 0.95, false, {"cull_mode": D})
	std("dough", "", 1, Color(0.87, 0.78, 0.6), 0.6, false); std("cheese", "", 1, Color(0.93, 0.88, 0.72), 0.55, false); std("phone_screen", "", 1, Color(0.2, 0.3, 0.42), 0.2, false, {"emission_enabled": true, "emission": Color(0.45, 0.6, 0.8), "emission_energy_multiplier": 0.8})
	std("scarf_cloth", "scarf", 2.2, Color(0.72, 0.66, 0.68), 0.9, false, {"cull_mode": D}); std("robe_cloth", "robe", 1.1, Color(0.72, 0.68, 0.68), 0.95, false, {"cull_mode": D}); std("slipper", "", 1, Color(0.16, 0.1, 0.09), 0.7, false); std("button", "", 1, Color(0.75, 0.68, 0.55), 0.4, false)
	quit()
