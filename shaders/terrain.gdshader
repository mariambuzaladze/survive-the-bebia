shader_type spatial;
render_mode diffuse_burley, specular_disabled;
// Vertex colour weights: R = trodden dirt, G = gravel road, B = garden soil, rest = grass.
uniform sampler2D grass_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D dirt_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D gravel_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D soil_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 grass_tint = vec3(0.40, 0.60, 0.27);
uniform vec3 dirt_tint = vec3(1.0);
uniform vec3 gravel_tint = vec3(1.0);
uniform vec3 forest_colour : source_color = vec3(0.10, 0.16, 0.05);
varying vec3 world;

void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec2 p = world.xz;
	vec3 g1 = texture(grass_tex, p * 0.42).rgb;
	vec3 g2 = texture(grass_tex, p.yx * 0.057).rgb;
	vec3 grass = g1 * (g2 * 1.5 + 0.25) * grass_tint;
	float detail = g1.g + g2.g * 0.6;
	vec3 dirt = texture(dirt_tex, p * 0.38).rgb * dirt_tint * (g2.g * 0.9 + 0.55);
	vec3 gravel = texture(gravel_tex, p * 0.5).rgb * gravel_tint;
	vec3 soil = texture(soil_tex, p * 0.6).rgb;
	vec3 w = smoothstep(0.28, 0.72, COLOR.rgb + (detail - 0.55) * 0.55 * step(0.02, COLOR.rgb));
	vec3 c = mix(grass, dirt, w.r);
	c = mix(c, gravel, w.g);
	c = mix(c, soil, w.b);
	float far = smoothstep(55.0, 150.0, length(p));
	ALBEDO = mix(c, forest_colour * (0.6 + g2.g * 1.1), far * 0.75);
	ROUGHNESS = 1.0;
}
