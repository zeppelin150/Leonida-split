shader_type spatial;
render_mode cull_disabled, diffuse_burley, depth_draw_never, shadows_disabled;
// The wave a hull pushes aside: thick against her side, in shreds farther out.

uniform float strong = 0.0;

float grain(vec2 p) {
	vec2 f = fract(p);
	vec2 i = floor(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = fract(sin(dot(i, vec2(12.98, 78.23))) * 43758.5);
	float b = fract(sin(dot(i + vec2(1, 0), vec2(12.98, 78.23))) * 43758.5);
	float c = fract(sin(dot(i + vec2(0, 1), vec2(12.98, 78.23))) * 43758.5);
	float d = fract(sin(dot(i + vec2(1, 1), vec2(12.98, 78.23))) * 43758.5);
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

void fragment() {
	float shreds = grain(vec2(UV.x * 4.0, UV.y * 34.0 - TIME * 4.0)) * 0.6 + grain(vec2(UV.x * 11.0, UV.y * 90.0 - TIME * 7.0)) * 0.4;
	float out_there = 1.0 - smoothstep(0.1, 1.0, UV.x);
	ALBEDO = vec3(0.88, 0.95, 0.96);
	ALPHA = strong * clamp(out_there * 1.5 - (1.0 - shreds) * 0.9, 0.0, 1.0) * smoothstep(0.0, 0.12, UV.y) * 0.9;
	ROUGHNESS = 0.9;
}
