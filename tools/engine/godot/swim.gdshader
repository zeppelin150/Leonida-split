shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Sharks on a set course. The script moves them; this bends the body, more toward the tail.

uniform vec3 tint = vec3(1.0);

void vertex() {
	float back = max(VERTEX.z + 0.4, 0.0);
	VERTEX.x += sin(TIME * 4.2 + INSTANCE_CUSTOM.x - VERTEX.z * 2.6) * (0.03 + back * 0.11);
}

void fragment() {
	ALBEDO = COLOR.rgb * tint;
	ROUGHNESS = 0.55;
}
