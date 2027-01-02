shader_type spatial;
render_mode cull_disabled, diffuse_burley, depth_draw_never, shadows_disabled;
// The wake of a boat: churned water behind her propellers that thins out, and a low wave running off to each side. The foam lies still
// on the sea while she runs on, so its pattern is taken from the place in the world.

uniform float strong = 0.0;
uniform vec2 size = vec2(4.0, 20.0);          // how wide and how long the sheet is, metres
uniform float beam = 4.0;
varying vec3 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float grain(vec2 p) {
	vec2 f = fract(p);
	vec2 i = mod(floor(p), 289.0);
	f = f * f * (3.0 - 2.0 * f);
	float a = fract(sin(dot(i, vec2(12.98, 78.23))) * 43758.5);
	float b = fract(sin(dot(i + vec2(1, 0), vec2(12.98, 78.23))) * 43758.5);
	float c = fract(sin(dot(i + vec2(0, 1), vec2(12.98, 78.23))) * 43758.5);
	float d = fract(sin(dot(i + vec2(1, 1), vec2(12.98, 78.23))) * 43758.5);
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

void fragment() {
	float back = UV.y * size.y;
	float side = abs(UV.x - 0.5) * size.x;
	float foam = grain(spot.xz * 0.9) * 0.45 + grain(spot.xz * 2.7 + TIME * 0.2) * 0.35 + grain(spot.xz * 7.0 - TIME * 0.3) * 0.2;
	float wash = (1.0 - smoothstep(beam * 0.28, beam * 0.55 + back * 0.035, side)) * (1.0 - smoothstep(0.0, 0.95, UV.y));
	float arm = beam * 0.5 + back * 0.17;
	float wide = 0.35 + back * 0.03;
	float arms = (1.0 - smoothstep(0.0, wide, abs(side - arm))) * pow(1.0 - UV.y, 1.5) * 0.75;
	float much = clamp(wash * 1.15 + arms, 0.0, 1.0) * strong;
	ALBEDO = mix(vec3(0.45, 0.72, 0.76), vec3(0.90, 0.96, 0.97), foam);
	ALPHA = clamp(much * 1.35 - (1.0 - foam) * 1.15, 0.0, 1.0) * 0.9 * smoothstep(0.0, 0.02, UV.y) + much * 0.10;
	ROUGHNESS = 0.9;
}
