shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Plain blocks. Faint lines at every floor give a sense of size, and at night some of the windows light up.

global uniform float night;
const float FLOOR = 3.3;          // metres
const float BAY = 3.6;
varying flat vec2 mark;          // what it is, with 50 added when it's tall enough for floors, and a number of its own
varying vec3 spot;
varying vec3 way;

vec3 shade(int kind) {
	switch (kind) {
		case 1: return vec3(0.400, 0.405, 0.430);          // no known name
		case 2: return vec3(0.330, 0.250, 0.170);          // piers
		case 3: return vec3(0.360, 0.380, 0.400);          // masts
		case 4: return vec3(0.400, 0.450, 0.430);          // tanks
		case 5: return vec3(0.270, 0.360, 0.470);          // boats
		case 6: return vec3(0.380, 0.420, 0.460);          // canopies
		case 7: return vec3(0.440, 0.395, 0.345);          // only on the drawn map
		case 8: return vec3(0.520, 0.440, 0.330);          // signs
		case 20: return vec3(0.105, 0.106, 0.112);          // the road on a raised street
		case 21: return vec3(0.330, 0.325, 0.310);          // and its concrete
		case 22: return vec3(0.170, 0.145, 0.125);          // tracks
	}
	return vec3(0.500, 0.485, 0.455);
}

float dice(vec2 at) {
	return fract(sin(dot(at, vec2(12.9898, 78.233))) * 43758.5453);
}

void vertex() {
	mark = UV;
	spot = VERTEX;
	way = NORMAL;
}

void fragment() {
	int kind = int(mark.x + 0.5);
	bool tall = kind >= 50;
	vec3 base = shade(tall ? kind - 50 : kind) * (0.90 + 0.18 * mark.y);
	if (kind == 20 && way.y < 0.7) {
		base = shade(21);
	}
	if (tall && abs(way.y) < 0.5) {
		vec2 at = vec2(dot(spot.xz, normalize(vec2(-way.z, way.x))) / BAY, spot.y / FLOOR);
		vec2 size = fwidth(at);
		vec2 in_bay = fract(at);
		float clear = 1.0 - smoothstep(0.25, 0.9, max(size.x, size.y));
		float pane = smoothstep(0.18, 0.18 + size.x + 0.02, in_bay.x) * (1.0 - smoothstep(0.80, 0.82 + size.x, in_bay.x)) * smoothstep(0.28, 0.30 + size.y, in_bay.y) * (1.0 - smoothstep(0.82, 0.84 + size.y, in_bay.y));
		base = mix(base, base * vec3(0.74, 0.80, 0.87), pane * clear * 0.75 + (1.0 - clear) * 0.26);
		float lit = step(0.66, dice(floor(at) + floor(mark.y * 991.0)));
		EMISSION = vec3(1.0, 0.74, 0.42) * night * mix(0.12, pane * lit, clear) * 1.1;
	}
	ALBEDO = base;
	ROUGHNESS = 0.85;
	SPECULAR = 0.25;
}
