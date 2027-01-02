shader_type canvas_item;
// Rain on the windscreen in front of the skipper, above the top of the dashboard, and the arcs two wipers keep clear.

uniform sampler2D view : hint_screen_texture, filter_linear;
uniform float wet = 0.0;
uniform float wiping = 0.0;
uniform float brow = 0.5;          // where the dashboard begins, as a share of the height
uniform float shape = 1.78;

float dice(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5);
}

vec3 drops(vec2 at, float size, float when) {
	vec2 cell = floor(at * size);
	vec2 off = fract(at * size) - 0.5;
	float seed = dice(cell);
	float life = fract(when * 0.35 + seed);
	off -= (vec2(dice(cell + 3.1), dice(cell + 7.7)) - 0.5) * 0.5 + vec2(0.0, life * 0.2);
	float drop = (1.0 - smoothstep(0.10, 0.24, length(off * vec2(1.0, 0.8)))) * step(seed, wet * 0.8) * (1.0 - life);
	return vec3(off * drop, drop);
}

void fragment() {
	vec2 at = vec2(UV.x * shape, UV.y);
	float glass = 1.0 - smoothstep(brow - 0.02, brow + 0.02, UV.y);
	float clear = 0.0;
	for (int n = 0; n < 2; n++) {
		vec2 from = at - vec2(shape * (0.27 + 0.46 * float(n)), brow + 0.05);
		float turn = atan(from.y, from.x) + PI * 0.5;
		clear = max(clear, (1.0 - smoothstep(0.42, 0.44, length(from))) * (1.0 - smoothstep(0.95, 1.0, abs(turn))));
	}
	vec3 rain = drops(at, 26.0, TIME) + drops(at + 4.7, 44.0, TIME * 1.3);
	rain *= glass * mix(1.0, 1.0 - 0.9 * clear, wiping);
	COLOR = vec4(texture(view, SCREEN_UV - rain.xy * 0.16).rgb * (1.0 + rain.z * 0.12), 1.0);
}
