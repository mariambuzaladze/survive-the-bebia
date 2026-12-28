shader_type sky;
// The painted summer sky, warmed and darkened as the day ends.
uniform sampler2D panorama : source_color, filter_linear, repeat_enable;
uniform float energy = 1.35;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 glow : source_color = vec3(1.0, 0.45, 0.2);
uniform vec3 glow_direction = vec3(-0.93, 0.1, 0.35);
uniform float glow_amount = 0.0;
uniform float stars = 0.0;

float hash(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }

void sky() {
	vec3 c = texture(panorama, SKY_COORDS).rgb * energy * tint;
	float toward = max(dot(normalize(EYEDIR * vec3(1.0, 0.6, 1.0)), normalize(glow_direction)), 0.0);
	float horizon = exp(-max(EYEDIR.y, 0.0) * 5.0);
	c += glow * glow_amount * (pow(toward, 3.0) * horizon * 1.1 + horizon * 0.16);
	if (stars > 0.0 && !AT_CUBEMAP_PASS && EYEDIR.y > 0.05) {
		vec3 cell = floor(EYEDIR * 190.0);
		c += step(0.9983, hash(cell)) * stars * smoothstep(0.05, 0.3, EYEDIR.y) * 0.8;
	}
	COLOR = c;
}
