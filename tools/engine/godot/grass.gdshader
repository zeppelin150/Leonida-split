shader_type spatial;
render_mode world_vertex_coords, cull_disabled, diffuse_burley, specular_disabled;
// Grass that is only ever drawn near the camera. Each tuft keeps its place in the world and jumps
// to the far side of the patch when you walk past it. Height and thickness come from the ground.

uniform sampler2D heights : filter_linear, repeat_disable;
uniform sampler2D cover : filter_linear, repeat_disable;      // how thick, how wild
uniform sampler2D grain : filter_linear_mipmap, repeat_enable;
uniform vec2 middle;
uniform vec2 size;
uniform vec2 samples;
uniform float span = 40.0;       // width of the patch that follows the camera
uniform float tall = 1.0;
varying float up;
varying vec3 shade;

float pick(vec2 p) {
	return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453);
}

void vertex() {
	vec3 root = MODEL_MATRIX[3].xyz;
	vec3 blade = VERTEX - root;
	vec2 eye = CAMERA_POSITION_WORLD.xz;
	vec2 spot = root.xz + span * floor((eye - root.xz) / span + 0.5);
	float own = pick(floor(spot * 7.0));
	spot += (vec2(own, pick(spot.yx)) - 0.5) * 0.9;
	vec2 uv = ((spot - middle) / size + 0.5) * (samples - 1.0) / samples + 0.5 / samples;
	vec2 grass = textureLod(cover, uv, 0.0).rg;
	float inside = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
	float here = inside * smoothstep(0.25, 0.6, grass.r - own * 0.45);
	float edge = 1.0 - smoothstep(span * 0.36, span * 0.49, distance(spot, eye));
	float height = mix(0.13, 0.62, grass.g * grass.g + 0.15 * grass.g) * (0.7 + 0.6 * own) * tall;
	up = clamp(blade.y, 0.0, 1.0);
	float sway = sin(TIME * 1.7 + spot.x * 0.35 + spot.y * 0.27) * 0.10 + sin(TIME * 3.1 + own * 6.0) * 0.03;
	float scale = here * edge;
	VERTEX = vec3(spot.x, textureLod(heights, uv, 0.0).r - 0.02, spot.y) + vec3(blade.x, 0.0, blade.z) * scale * (0.75 + grass.g * 0.7) + vec3(sway * up * up * height, blade.y * height * scale, 0.0);
	NORMAL = normalize(vec3(blade.x * 0.25, 1.0, blade.z * 0.25));
	float wide = textureLod(grain, spot * 0.013, 0.0).r;
	vec3 lush = mix(vec3(0.050, 0.125, 0.020), vec3(0.105, 0.190, 0.035), wide);
	shade = mix(lush, vec3(0.215, 0.225, 0.070), clamp(grass.g * 0.75 - 0.25 + own * 0.25, 0.0, 0.7));
}

void fragment() {
	ALBEDO = shade * mix(0.55, 1.45, up);
	ROUGHNESS = 0.95;
	BACKLIGHT = shade * 0.35;
}
