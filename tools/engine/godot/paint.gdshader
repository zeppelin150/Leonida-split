shader_type spatial;
#if defined(LEAFY)
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, alpha_to_coverage;
#elif defined(VEIL)
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, depth_prepass_alpha;
#elif defined(PANE)
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
#define GLASS
#else
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
#endif
// What nearly everything on our own models is painted with. It does what Godot's standard material does, except that the colours in
// the corners stay between black and white. A strip thinner than a pixel is read from beyond its own edge, where its colours have run
// on below black and far above white, and with lamps about that put sparks along every cornice.
// shop_paints.gd makes the other kinds of it: CUT for holes, LEAFY for holes whose edges melt, VEIL for wire and netting, which from
// some way off are no more than a haze, GLASS for what one sees through, and PANE for glass that is there from one side only: a
// window that is dark from outside has a clear sheet of its own for whoever is inside.

uniform sampler2D colours : source_color, hint_default_white, filter_linear_mipmap_anisotropic;
uniform sampler2D bumps : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D packed : hint_default_white, filter_linear_mipmap_anisotropic;
uniform float bump = 1.0;
uniform float rough = 1.0;
uniform float metal = 0.0;
uniform float cut = 0.5;
uniform vec3 through = vec3(0.0);

void fragment() {
	vec4 paint = texture(colours, UV) * clamp(COLOR, 0.0, 1.0);
	vec3 hollows = texture(packed, UV).rgb;
	ALBEDO = paint.rgb;
	AO = hollows.r;
	ROUGHNESS = rough * hollows.g;
	METALLIC = metal * hollows.b;
	NORMAL_MAP = texture(bumps, UV).rgb;
	NORMAL_MAP_DEPTH = bump;
#if defined(CUT) || defined(LEAFY)
	ALPHA = paint.a;
	ALPHA_SCISSOR_THRESHOLD = cut;
#endif
#ifdef LEAFY
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(colours, 0));
#endif
#if defined(GLASS)
	ALPHA = paint.a;
#elif defined(VEIL)
	ALPHA = paint.a * mix(1.0, 0.2, smoothstep(12.0, 80.0, -VERTEX.z));          // or a net would look like a sail from down the street
#endif
#if defined(LEAFY) || defined(GLASS)
	BACKLIGHT = through;
#endif
}
