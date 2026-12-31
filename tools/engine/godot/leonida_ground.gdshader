shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
// Bends a flat grid to the real heights and paints streets, railways and paving on it with clean edges.

uniform sampler2D heights : filter_linear, repeat_disable;
uniform sampler2D cover : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D streets : filter_linear_mipmap_anisotropic, repeat_disable;          // metres from the edge of a street, of a railway, and paving
uniform sampler2D grain : filter_linear_mipmap_anisotropic, repeat_enable;
const vec3 ASPHALT = vec3(0.105, 0.106, 0.112);
const vec3 BALLAST = vec3(0.150, 0.120, 0.098);
const vec3 PAVING = vec3(0.345, 0.338, 0.318);
varying vec3 spot;

void vertex() {
	VERTEX.y = texelFetch(heights, ivec2(UV * 128.0 + 1.5), 0).r - UV2.x * 12.0;
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float edge(float far) {
	float blur = max(fwidth(far), 0.06);
	return 1.0 - smoothstep(-blur, blur, far);
}

void fragment() {
	vec2 at = (UV * 128.0 + 1.5) / 131.0;
	vec2 one = vec2(1.0 / 131.0, 0.0);
	vec2 rise = vec2(texture(heights, at + one.xy).r - texture(heights, at - one.xy).r, texture(heights, at + one.yx).r - texture(heights, at - one.yx).r) / 8.0;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(-rise.x, 1.0, -rise.y)), 0.0)).xyz);
	float fine = texture(grain, spot.xz * 0.9).r;
	float wide = texture(grain, spot.xz * 0.013).r;
	vec3 base = texture(cover, (UV * 128.0 + 1.0) / 130.0).rgb * 0.62 * mix(0.84, 1.14, fine) * mix(0.90, 1.08, wide);
	base = mix(base, base * vec3(0.72, 0.68, 0.62), smoothstep(0.45, 0.95, length(rise)));          // bare rock on steep ground
	vec3 lines = texture(streets, (UV * 256.0 + 1.0) / 258.0).rgb;
	float street = lines.r * 15.9375 - 8.0;
	base = mix(base, PAVING * mix(0.92, 1.05, fine), smoothstep(0.35, 0.65, lines.b));
	base = mix(base, BALLAST * mix(0.7, 1.3, fine), edge(lines.g * 15.9375 - 8.0));
	base = mix(base, ASPHALT * mix(0.88, 1.12, fine), edge(street));
	base = mix(base, vec3(0.42), (edge(street + 0.40) - edge(street + 0.52)) * (1.0 - smoothstep(0.05, 0.25, fwidth(street))) * 0.7);          // a pale line along each side
	ALBEDO = base;
	ROUGHNESS = 0.95;
	SPECULAR = 0.15;
}
