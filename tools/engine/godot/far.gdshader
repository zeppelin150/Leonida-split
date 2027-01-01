shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// The plain version of one of our own models, for copies far off. Every corner brings its own colour, and roughness and metal
// in half a byte each.

varying vec3 colour;
varying flat vec2 kind;

void vertex() {
	colour = mix(CUSTOM0.rgb / 12.92, pow((CUSTOM0.rgb + 0.055) / 1.055, vec3(2.4)), step(0.04045, CUSTOM0.rgb));
	float both = round(CUSTOM0.a * 255.0);
	kind = vec2(floor(both / 16.0), mod(both, 16.0)) / 15.0;
}

void fragment() {
	ALBEDO = clamp(colour, 0.0, 1.0);          // see paint.gdshader
	ROUGHNESS = kind.x;
	METALLIC = kind.y;
}
