shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Water in pools and fountains. Two layers of ripples slide over each other, and the net of light moves with them. Where a
// sheet of it hangs in the air, the ripples run down.

uniform sampler2D colours : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D bumps : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
global uniform float night;
varying float falling;

void vertex() {
	falling = smoothstep(0.5, 0.2, abs(normalize(MODEL_NORMAL_MATRIX * NORMAL).y));
}

void fragment() {
	vec2 one = UV + mix(vec2(0.021, 0.013), vec2(0.0, -0.55), falling) * TIME;
	vec2 two = UV * 1.37 - mix(vec2(0.017, 0.024), vec2(0.0, 0.8), falling) * TIME;
	vec4 a = texture(colours, one);
	vec4 b = texture(colours, two);
	vec2 slope = (texture(bumps, one).rg + texture(bumps, two).rg) * 0.5;
	vec4 tint = clamp(COLOR, 0.0, 1.0);
	ALBEDO = min(a.rgb, b.rgb) * tint.rgb;
	ALPHA = max(a.a, b.a) * tint.a;
	NORMAL_MAP = vec3(slope, 1.0);
	NORMAL_MAP_DEPTH = 0.6;
	ROUGHNESS = 0.06;
	SPECULAR = 0.6;
	EMISSION = tint.rgb * vec3(0.5, 0.9, 1.0) * night * 0.35 * a.rgb;
}
