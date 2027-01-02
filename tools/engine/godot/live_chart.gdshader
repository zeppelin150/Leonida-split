shader_type canvas_item;
// One ground map as a sea chart: shallow water pale, deep water dark, a line at two, five, ten and twenty metres, and the land.

uniform sampler2D heights : filter_linear, repeat_disable;
uniform vec2 origin;          // what is in the middle of the screen, metres from the middle of this map
uniform vec2 size;          // of the map, metres
uniform vec2 screen;          // in pixels
uniform float scale = 1.0;          // metres to a pixel
uniform float keel = 1.0;          // what she needs under her

float line_at(float depth, float mark, float wide) {
	return 1.0 - smoothstep(0.0, wide, abs(depth - mark) / max(fwidth(depth), 0.0001));
}

void fragment() {
	vec2 off = origin + (UV - 0.5) * screen * scale;
	vec2 at = off / size + 0.5;
	if (at.x < 0.0 || at.y < 0.0 || at.x > 1.0 || at.y > 1.0) {
		discard;
	}
	float depth = -texture(heights, at).r;
	vec3 water = mix(vec3(0.118, 0.38, 0.46), vec3(0.055, 0.235, 0.325), smoothstep(1.5, 2.5, depth));
	water = mix(water, vec3(0.035, 0.155, 0.235), smoothstep(4.8, 5.2, depth));
	water = mix(water, vec3(0.022, 0.095, 0.155), smoothstep(9.7, 10.3, depth));
	water = mix(water, vec3(0.014, 0.060, 0.105), smoothstep(19.5, 20.5, depth));
	float marks = max(max(line_at(depth, 2.0, 1.1), line_at(depth, 5.0, 1.1)), max(line_at(depth, 10.0, 1.1), line_at(depth, 20.0, 1.1)));
	water = mix(water, vec3(0.20, 0.52, 0.60), marks * 0.55);
	float hatch = step(0.72, fract((FRAGCOORD.x + FRAGCOORD.y) / 13.0));
	water = mix(water, vec3(0.95, 0.62, 0.14), hatch * 0.5 * (1.0 - smoothstep(keel, keel + 0.15, depth)));
	vec3 land = mix(vec3(0.235, 0.225, 0.175), vec3(0.31, 0.295, 0.23), smoothstep(0.5, 6.0, -depth));
	vec3 paint = mix(land, water, smoothstep(-0.15, 0.1, depth));
	paint = mix(paint, vec3(0.90, 0.84, 0.64), line_at(depth, 0.0, 1.7));
	COLOR = vec4(paint, 1.0);
}
