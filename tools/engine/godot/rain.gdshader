shader_type spatial;
render_mode skip_vertex_transform, unshaded, cull_disabled, depth_draw_never, shadows_disabled;
// Streaks in a box that travels with the camera.

uniform float heavy = 0.0;
uniform float lean = 0.1;
global uniform float night;
const vec3 BOX = vec3(34.0, 20.0, 34.0);

void vertex() {
	float n = float(INSTANCE_ID);
	vec3 seed = fract(sin(vec3(n * 12.98, n * 78.23 + 1.7, n * 37.72 + 4.1)) * 43758.5453);
	vec3 fall = vec3(-lean * 0.45, -1.05 - seed.x * 0.2, 0.0) * TIME;
	vec3 at = CAMERA_POSITION_WORLD + (fract(seed + fall - CAMERA_POSITION_WORLD / BOX) - 0.5) * BOX;
	vec3 long = normalize(vec3(-lean * 0.75, -1.0, 0.0));
	vec3 wide = normalize(cross(long, at - CAMERA_POSITION_WORLD));
	float on = step(seed.z, heavy);
	at += (wide * VERTEX.x + long * VERTEX.y) * on;
	VERTEX = (VIEW_MATRIX * vec4(at, 1.0)).xyz;
}

void fragment() {
	ALBEDO = vec3(0.72, 0.80, 0.86) * mix(1.0, 0.25, night);
	ALPHA = 0.30 * (1.0 - abs(UV.y - 0.5) * 2.0);
}
