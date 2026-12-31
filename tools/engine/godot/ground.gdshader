shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// The island picture is about a metre per pixel, so grain and blades are added up close.

uniform sampler2D island : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 tint : source_color = vec3(0.86, 0.85, 0.82);
uniform float concrete = 0.0;          // 1 where plain grey in the picture is paving, and should look like it
varying vec3 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float fine = texture(grain, spot.xz * 0.9).r;
	float mid = texture(grain, spot.xz * 0.11).r;
	float wide = texture(grain, spot.xz * 0.013).r;
	vec3 base = texture(island, UV).rgb * tint;
	float green = smoothstep(0.0, 0.10, base.g - max(base.r, base.b));
	base *= mix(0.80, 1.18, fine) * mix(0.86, 1.12, mid) * mix(0.90, 1.08, wide);
	base = mix(base, base * vec3(0.72, 0.95, 0.60), green * fine);
	ALBEDO = base * base * 0.55 + base * 0.45;
	vec3 plain = texture(island, UV).rgb;
	float most = max(plain.r, max(plain.g, plain.b));
	float grey = 1.0 - smoothstep(0.13, 0.19, (most - min(plain.r, min(plain.g, plain.b))) / max(most, 0.001));
	ALBEDO = mix(ALBEDO, vec3(dot(plain, vec3(0.33))) * vec3(1.0, 0.99, 0.95) * mix(0.90, 1.06, fine) * mix(0.93, 1.05, wide), grey * concrete * smoothstep(0.0, 0.4, spot.y));
	ROUGHNESS = 0.96;
	SPECULAR = 0.15;
}
