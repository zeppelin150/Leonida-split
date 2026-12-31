shader_type spatial;
render_mode diffuse_burley;
// Mown park grass.

uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float fine = texture(grain, spot.xz * 0.9).r, wide = texture(grain, spot.xz * 0.02).r;
	float stripe = 0.94 + 0.12 * step(0.5, fract(spot.x * 0.12));
	ALBEDO = vec3(0.13, 0.25, 0.06) * mix(0.6, 1.4, fine) * mix(0.75, 1.25, wide) * stripe;
	ROUGHNESS = 0.95;
	SPECULAR = 0.1;
}
