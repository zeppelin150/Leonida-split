shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Building glass. After dark some windows are lit, a few of them bluish from a television.

global uniform float night;
varying vec3 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float pick(vec3 p) {
	return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
}

void fragment() {
	float room = pick(floor(spot / vec3(3.7, 2.9, 3.7)));
	ALBEDO = vec3(0.05, 0.10, 0.13);
	EMISSION = mix(vec3(1.0, 0.68, 0.34), vec3(0.45, 0.62, 1.0), step(0.93, room)) * night * step(0.52, room) * (0.7 + room);
	ROUGHNESS = 0.15;
	METALLIC = 0.1;
}
