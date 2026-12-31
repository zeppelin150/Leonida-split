shader_type spatial;
render_mode diffuse_burley;
// Promenade tile: a woven pattern of terracotta, cream and teal with pale grout.

varying vec3 spot;

void vertex() {
	spot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 at = spot.xz / 0.6;
	vec2 cell = floor(at), part = fract(at);
	float away = length(spot - CAMERA_POSITION_WORLD);
	float big = mod(floor(cell.x / 4.0) + floor(cell.y / 4.0), 2.0);
	float ring = step(max(abs(mod(cell.x, 4.0) - 1.5), abs(mod(cell.y, 4.0) - 1.5)), 1.0);
	vec3 paint = mix(vec3(0.50, 0.22, 0.12), vec3(0.66, 0.56, 0.42), big);
	paint = mix(paint, mix(vec3(0.68, 0.60, 0.46), vec3(0.08, 0.32, 0.33), big), ring);
	paint *= 0.9 + 0.2 * fract(sin(dot(cell, vec2(12.98, 78.23))) * 43758.5);
	float edge = step(0.05, part.x) * step(0.05, part.y);
	ALBEDO = mix(vec3(0.58, 0.54, 0.47), paint, mix(edge, 0.9, clamp(away / 60.0, 0.0, 1.0)));
	ROUGHNESS = 0.55;
}
