shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_disabled;
// Shared by every leaf, grass and flower card. Vertex colour carries baked shade.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 tint : source_color = vec3(1.0);
uniform float brightness = 1.0;
uniform float cutoff = 0.42;
uniform float sway = 0.03;         // metres at the tip
uniform float sway_height = 3.0;   // height where sway reaches full strength
uniform float glow_through = 0.35; // light passing through leaves
uniform float ground_shade = 0.0;  // darken the base of grass
uniform float tex_size = 512.0;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float k = clamp(VERTEX.y / sway_height, 0.0, 1.0);
	float gust = 0.6 + 0.4 * sin(TIME * 0.6 + w.x * 0.07 + w.z * 0.05);
	vec2 s = vec2(sin(TIME * 1.7 + w.x * 0.9 + w.z * 0.4), cos(TIME * 1.3 + w.z * 0.8 + w.x * 0.3));
	VERTEX.xz += s * sway * gust * k * k;
	COLOR.rgb *= mix(1.0, smoothstep(-0.15, 0.7, 1.0 - UV.y), ground_shade);
}

void fragment() {
	vec4 c = texture(albedo_tex, UV);
	// keep distant foliage from dissolving as mipmaps blur the alpha
	vec2 dx = dFdx(UV) * tex_size;
	vec2 dy = dFdy(UV) * tex_size;
	float lod = max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy))));
	ALPHA = c.a * (1.0 + lod * 0.28);
	ALPHA_SCISSOR_THRESHOLD = cutoff;
	ALBEDO = c.rgb * tint * brightness * COLOR.rgb;
	if (!FRONT_FACING) { NORMAL = -NORMAL; }   // normals point out of the crown on both sides
	BACKLIGHT = ALBEDO * glow_through;
	ROUGHNESS = 1.0;
}
