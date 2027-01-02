shader_type spatial;
render_mode unshaded;
// A screen at a helm: what is drawn on it, dimmed after dark so that it doesn't blind the skipper. From the seat a point of the view
// covers several of the screen's own, so it takes the mean of sixteen places. Otherwise small letters would fall to pieces.

global uniform float night;
uniform sampler2D page : source_color, filter_linear, repeat_disable;
uniform float awake = 0.0;

void fragment() {
	vec2 across = dFdx(UV);
	vec2 down = dFdy(UV);
	vec3 sum = vec3(0.0);
	for (int n = 0; n < 16; n++) {
		vec2 part = (vec2(float(n % 4), float(n / 4)) + 0.5) / 4.0 - 0.5;
		sum += texture(page, UV + across * part.x + down * part.y).rgb;
	}
	ALBEDO = mix(vec3(0.004, 0.006, 0.008), sum / 16.0 * mix(1.15, 0.5, night), awake);
}
