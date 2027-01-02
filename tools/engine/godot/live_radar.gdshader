shader_type canvas_item;
// A radar: echoes by bearing and distance, brightest where the sweep has just been.

uniform sampler2D echoes : filter_linear, repeat_enable;
uniform float sweep = 0.0;          // where it is, as a share of the whole round

void fragment() {
	vec2 off = (UV - 0.5) * 2.0;
	float far = length(off);
	float round_ = fract(atan(off.x, -off.y) / TAU);
	float age = fract(sweep - round_);
	float echo = far < 1.0 ? texture(echoes, vec2(round_, far)).r : 0.0;
	vec3 paint = vec3(0.012, 0.045, 0.060);
	paint += vec3(0.03, 0.20, 0.24) * pow(1.0 - age, 6.0) * 0.9;
	vec3 hue = mix(vec3(0.05, 0.42, 0.48), vec3(0.55, 1.0, 0.98), smoothstep(0.35, 0.95, echo));
	paint = mix(paint, hue, smoothstep(0.08, 0.30, echo) * mix(0.55, 1.0, pow(1.0 - age, 2.0)));
	float edge = fwidth(far);
	COLOR = vec4(paint, 1.0 - smoothstep(1.0 - edge * 1.5, 1.0, far));
}
