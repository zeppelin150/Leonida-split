shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;
// Lakes, rivers and pools, which lie higher than the sea.

uniform sampler2D waves : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 spot;
varying flat vec2 mark;          // 1 for a pool

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	mark = UV;
}

float height(vec2 p) {
	return texture(waves, p * 0.05 + TIME * vec2(0.006, 0.004)).r;
}

void fragment() {
	float chop = 0.35 / (1.0 + length(VERTEX) * 0.01);
	float here = height(spot.xz);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3((here - height(spot.xz + vec2(0.6, 0.0))) * chop, 0.6, (here - height(spot.xz + vec2(0.0, 0.6))) * chop)), 0.0)).xyz);
	ALBEDO = mix(vec3(0.045, 0.150, 0.165), vec3(0.12, 0.60, 0.68), mark.x);
	ROUGHNESS = 0.08;
	SPECULAR = 0.5;
}
