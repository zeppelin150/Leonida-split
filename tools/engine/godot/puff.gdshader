shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Smoke, fire, spray and dust. Each copy is written once, when it appears, and works out the rest from the clock:
// column 0 of its transform is how it was thrown, column 1 is (rise, drag, glow), column 2 is (when, how long it
// lasts), column 3 where it began. Its custom data holds its size at first and at the end; that is only half precision,
// so times can't go there.

uniform float now;
global uniform float night;
varying float age;
varying float glow;
varying vec2 disc;

float grain(vec2 p) {
	return fract(sin(dot(floor(p), vec2(12.98, 78.23))) * 43758.5);
}

float soft(vec2 p) {
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(grain(p), grain(p + vec2(1, 0)), f.x), mix(grain(p + vec2(0, 1)), grain(p + vec2(1, 1)), f.x), f.y);
}

void vertex() {
	vec2 when = MODEL_MATRIX[2].xy;
	float t = now - when.x;
	age = t / max(when.y, 0.001);
	vec3 thrown = MODEL_MATRIX[0].xyz;
	vec3 kind = MODEL_MATRIX[1].xyz;
	float drag = max(kind.y, 0.001);
	vec3 at = MODEL_MATRIX[3].xyz + thrown * (1.0 - exp(-drag * t)) / drag + vec3(0.35, 0.0, 0.12) * t * step(0.0, kind.x) + vec3(0.0, 0.5 * kind.x * t * t, 0.0);
	float size = age < 0.0 || age > 1.0 ? 0.0 : mix(INSTANCE_CUSTOM.x, INSTANCE_CUSTOM.y, sqrt(max(age, 0.0)));
	glow = kind.z;
	float spin = fract(when.x) * 44.0 + t * 0.3;
	disc = VERTEX.xy * 2.0;
	vec2 corner = vec2(VERTEX.x * cos(spin) - VERTEX.y * sin(spin), VERTEX.x * sin(spin) + VERTEX.y * cos(spin));
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz + vec3(corner * size, 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	float away = length(disc);
	float cloud = soft(disc * 2.2 + 7.0) * 0.6 + soft(disc * 5.0 + 3.0) * 0.4;
	float edge = 1.0 - smoothstep(0.25, 1.0, away + (cloud - 0.5) * 0.7);
	float fade = smoothstep(0.0, 0.06, age) * (1.0 - smoothstep(0.45, 1.0, age));
	ALBEDO = COLOR.rgb * (glow > 0.0 ? 1.0 + glow * (1.0 - age) : mix(1.0, 0.16, night) * (0.75 + cloud * 0.5));
	ALPHA = clamp(COLOR.a * edge * fade, 0.0, 1.0);
}
