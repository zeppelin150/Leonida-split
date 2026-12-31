shader_type spatial;
render_mode cull_disabled, diffuse_burley, depth_draw_never, shadows_disabled;
// White water behind a boat: two arms and a churned middle, fading astern.

varying float strong;

void vertex() {
	strong = INSTANCE_CUSTOM.x;
	VERTEX.x *= mix(0.45, 1.0, UV.y);
}

float foam(vec2 p) {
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
	float across = abs(UV.x - 0.5) * 2.0;
	float arms = smoothstep(0.62, 0.86, across) * (1.0 - smoothstep(0.90, 1.0, across));
	float middle = (1.0 - smoothstep(0.0, 0.5, across)) * (1.0 - smoothstep(0.0, 0.75, UV.y));
	float broken = foam(vec2(UV.x * 9.0, UV.y * 16.0 - TIME * 3.0)) * 0.6 + foam(vec2(UV.x * 24.0, UV.y * 40.0 - TIME * 5.0)) * 0.4;
	ALBEDO = vec3(0.88, 0.95, 0.96);
	ALPHA = strong * clamp((arms + middle * 1.1) * (0.25 + broken), 0.0, 1.0) * (1.0 - UV.y) * 0.85;
	ROUGHNESS = 0.9;
}
