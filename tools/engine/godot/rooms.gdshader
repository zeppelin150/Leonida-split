shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Windows of our own models: a picture of the room behind dirty glass. After dark some of the rooms are lit, and a few
// flicker blue from a television (telly: from which number on). Each window carries a number of its own in its corners, mixed with
// where the house stands.
// By day a room has the light of its other windows, and a shop that of its lamps (daily), or it would be black under every awning.

uniform sampler2D colours : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D bumps : hint_normal, filter_linear_mipmap;
uniform sampler2D packed : hint_default_white, filter_linear_mipmap;
uniform vec3 lamplight = vec3(1.0, 0.70, 0.40);
uniform float haze = 0.006;
uniform vec3 daily = vec3(0.17, 0.165, 0.15);
uniform float telly = 0.94;
global uniform float night;
varying flat float own;

void vertex() {
	own = fract(COLOR.a * 13.7 + sin(dot(NODE_POSITION_WORLD.xz, vec2(12.9898, 78.233))) * 437.585);
}

void fragment() {
	vec3 room = texture(colours, UV).rgb * clamp(COLOR.rgb, 0.0, 1.0);
	vec3 rough = texture(packed, UV).rgb;
	ALBEDO = room;
	ROUGHNESS = rough.g;
	METALLIC = 0.0;
	NORMAL_MAP = vec3(texture(bumps, UV).rg, 1.0);
	NORMAL_MAP_DEPTH = 0.4;
	float set = step(telly, own);
	float beat = mix(1.0, 0.75 + 0.25 * sin(TIME * 7.0 + own * 40.0) * sin(TIME * 2.3), set);
	vec3 lit = (room + haze) * mix(lamplight, vec3(0.42, 0.60, 1.0), set) * (2.5 + 3.5 * own);
	lit /= 1.0 + 0.5 * max(lit.r, max(lit.g, lit.b));          // pale curtains would burn out to white
	EMISSION = lit * night * step(0.52, own) * beat + room * daily * (1.0 - night);
}
