shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, depth_draw_always;
// Clear over the sand, turquoise on the flats, dark blue in deep water.

uniform sampler2D depth_map : hint_depth_texture, filter_nearest, repeat_disable;
uniform sampler2D waves : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 flats : source_color = vec3(0.10, 0.62, 0.62);
uniform vec3 deep : source_color = vec3(0.015, 0.17, 0.30);
uniform float rough = 1.0;          // 1 in fair weather, about 3 in a storm
uniform vec2 middle = vec2(0.0);          // where the middle of the world is on the map, so the waves carry on when it moves
uniform vec3 lake = vec3(0.0, 0.0, 1.0);          // the salt lake on La Salina: its middle on the map, and how far out the water is pink
uniform mat4 hull;          // from the world to the boat the player is at, whose inside is dry
uniform vec2 hull_rim[48];          // round her at the waterline
uniform int hull_count = 0;
uniform vec2 hull_size = vec2(1.0);          // how long she is, and how far she reaches under the water
varying vec3 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float height(vec2 p) {
	return texture(waves, p * 0.045 + TIME * vec2(0.008, 0.005)).r + 0.6 * texture(waves, p.yx * 0.13 - TIME * vec2(0.013, 0.009)).r;
}

// Whether a place on the water is inside her. Where a raised bow hangs clear of the sea there is water under it.
bool dry() {
	vec3 near = (hull * vec4(spot, 1.0)).xyz;
	float bow = clamp((-near.z / hull_size.x - 0.1) / 0.4, 0.0, 1.0);
	if (near.y < -hull_size.y * (1.0 - bow * bow)) {
		return false;
	}
	bool inside = false;
	for (int n = 0, last = hull_count - 1; n < hull_count; last = n++) {
		vec2 a = hull_rim[n];
		vec2 b = hull_rim[last];
		if ((a.y > near.z) != (b.y > near.z) && near.x < (b.x - a.x) * (near.z - a.y) / (b.y - a.y) + a.x) {
			inside = !inside;
		}
	}
	return inside;
}

void fragment() {
	if (hull_count > 0 && dry()) {
		discard;
	}
	vec4 behind = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(depth_map, SCREEN_UV).r, 1.0);
	vec3 ground = (INV_VIEW_MATRIX * vec4(behind.xyz / behind.w, 1.0)).xyz;
	float below = max(0.0, spot.y - ground.y);
	float away = length(spot - CAMERA_POSITION_WORLD);
	float chop = 0.55 * rough / (1.0 + away * 0.006);
	vec2 at = spot.xz + middle;
	float here = height(at);
	vec3 bump = normalize(vec3((here - height(at + vec2(0.6, 0.0))) * chop, 0.6, (here - height(at + vec2(0.0, 0.6))) * chop));
	NORMAL = normalize((VIEW_MATRIX * vec4(bump, 0.0)).xyz);
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 4.0);
	ALBEDO = mix(flats, deep, 1.0 - exp(-below * 0.16));
	float caps = smoothstep(0.88, 1.12, here) * clamp((rough - 1.4) * 0.7, 0.0, 0.8) / (1.0 + away * 0.002);
	ALBEDO = mix(ALBEDO, vec3(0.82, 0.88, 0.90), caps);
	ALPHA = clamp(max(1.0 - exp(-below * 0.34), edge * 0.7) * smoothstep(0.0, 0.25, below) + 0.05, 0.0, 0.97);
	float salt = 1.0 - smoothstep(lake.z * 0.9, lake.z, distance(at, lake.xy));
	ALBEDO = mix(ALBEDO, vec3(0.80, 0.36, 0.42), salt * 0.9);
	ALPHA = mix(ALPHA, max(ALPHA, 0.62), salt * smoothstep(0.0, 0.1, below));
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
		ALBEDO = vec3(0.35, 0.75, 0.78) * (0.7 + here * 0.4);
		EMISSION = ALBEDO * 0.25;
		ALPHA = 0.75;
	}
	ROUGHNESS = 0.06;
	SPECULAR = 0.5;
}
