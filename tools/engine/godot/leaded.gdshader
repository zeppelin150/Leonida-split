shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Old coloured glass in churches: dark and a little shiny by day, lit from inside after dark.

global uniform float night;

void fragment() {
	vec3 glass = clamp(COLOR.rgb, 0.0, 1.0);
	ALBEDO = glass;
	ROUGHNESS = 0.16;
	EMISSION = (glass + 0.01) * vec3(1.0, 0.82, 0.58) * night * 5.0;
}
