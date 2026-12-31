shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Animals, boats and aircraft going round a circle. Each copy brings its own radius, turn rate and
// starting angle, so nothing has to be moved from the script.

uniform vec3 tint = vec3(1.0);
uniform vec2 motion = vec2(0.0);      // side to side, wing beat
uniform float leap = 0.0;

void vertex() {
	float radius = INSTANCE_CUSTOM.x, turn = INSTANCE_CUSTOM.y;
	float angle = INSTANCE_CUSTOM.z + TIME * turn;
	float own = INSTANCE_CUSTOM.z * 9.0;
	float size = length(MODEL_MATRIX[0].xyz);
	VERTEX.x += sin(TIME * 5.0 + own - VERTEX.z * 4.0) * motion.x * (0.35 + max(VERTEX.z, 0.0));
	VERTEX.y += abs(VERTEX.x) * motion.y * 1.6 * sin(TIME * 3.2 + own) * step(-0.2, sin(TIME * 0.35 + own));
	float arc = TIME * 1.3 + own;
	VERTEX.y += leap * (max(sin(arc), -0.35) * 1.3 - VERTEX.z * cos(arc) * 0.45);
	vec3 ahead = sign(turn) * vec3(-sin(angle), 0.0, cos(angle));
	vec3 right = vec3(-ahead.z, 0.0, ahead.x);
	VERTEX = right * VERTEX.x + vec3(0.0, VERTEX.y, 0.0) - ahead * VERTEX.z + vec3(cos(angle), 0.0, sin(angle)) * radius / size;
	NORMAL = right * NORMAL.x + vec3(0.0, NORMAL.y, 0.0) - ahead * NORMAL.z;
}

void fragment() {
	ALBEDO = COLOR.rgb * tint;
	ROUGHNESS = 0.7;
}
