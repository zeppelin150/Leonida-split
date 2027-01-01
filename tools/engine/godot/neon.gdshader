shader_type spatial;
render_mode cull_disabled;
// Glass tubing in whatever colour its corners have, and lamps: pale by day, bright after dark.

global uniform float night;
uniform vec3 hue = vec3(1.0);
uniform vec2 shine = vec2(0.35, 4.5);          // by day and by night

void fragment() {
	vec3 own = clamp(COLOR.rgb, 0.0, 1.0);
	ALBEDO = mix(vec3(0.7), own, 0.6);
	ROUGHNESS = 0.3;
	EMISSION = own * hue * mix(shine.x, shine.y, night);
}
