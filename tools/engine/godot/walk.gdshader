shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Moves a standing figure: legs swing from the hip, arms from the shoulder.
// Acts: 0 stand, 1 walk, 2 jog, 3 jumping jacks, 4 push-ups, 5 squats, 6 dance, 7 salute, 9 hold still.
// For the events: 10 aim, 11 fall over (phase 0 to 1), 12 hands up, 13 tread water, 14 swim, 15 hold a rod,
// 16 cower, 17 hold something out, 18 paddle, 19 kick, 20 kneel and aim, 21 crawl.

uniform vec3 tint = vec3(1.0);
uniform int fixed_act = -1;       // for groups that all do one thing; -1 takes it from each copy

const float HIP = 0.87;
const float SHOULDER = 1.44;

vec2 turn(vec2 p, float a) {
	return vec2(p.x * cos(a) - p.y * sin(a), p.x * sin(a) + p.y * cos(a));
}

void swing_limbs(inout vec3 v, float legs, float arms, float side) {
	if (v.y < HIP) {
		v.z += (HIP - v.y) * legs * side;
	} else if (abs(v.x) > 0.205 && v.y < SHOULDER) {
		v.z -= (SHOULDER - v.y) * arms * side;
	}
}

void raise_arms(inout vec3 v, float angle, float side) {
	if (abs(v.x) > 0.205 && v.y > HIP - 0.1 && v.y < SHOULDER) {
		vec2 arm = vec2(abs(v.x) - 0.24, v.y - 1.40);
		arm = turn(arm, angle);
		v.x = side * (arm.x + 0.24);
		v.y = arm.y + 1.40;
	}
}

void crouch(inout vec3 v, float down) {
	if (v.y < HIP) {
		float bend = v.y / HIP;
		v.z += sin(bend * PI) * down * 0.9;
		v.y *= 1.0 - down;
	} else {
		v.y -= HIP * down;
		v.z -= down * 0.25;
	}
}

// Both arms, swung forward from the shoulder: 0 hangs down, 1 points straight ahead.
void reach(inout vec3 v, float lift, float side, float inward) {
	if (abs(v.x) > 0.205 && v.y > HIP - 0.1 && v.y < SHOULDER) {
		float along = SHOULDER - v.y;
		float angle = lift * 0.5 * PI;
		v.y = SHOULDER - 0.05 - along * cos(angle) - v.z * sin(angle);
		v.z = -along * sin(angle) + v.z * cos(angle);
		v.x = side * (0.25 - along * inward);
	}
}

// Tips the whole figure about its feet or its hips.
void tip(inout vec3 v, inout vec3 n, float angle, float about) {
	vec2 p = turn(vec2(v.z, v.y - about), angle);
	v.z = p.x;
	v.y = p.y + about;
	vec2 q = turn(vec2(n.z, n.y), angle);
	n = vec3(n.x, q.y, q.x);
}

void event_acts(int act, inout vec3 v, inout vec3 n, float phase, float side, float own) {
	if (act == 10) {
		if (v.y < HIP) {
			v.z += (HIP - v.y) * side * 0.22;
		}
		reach(v, 1.0, side, 0.28);
		v.z += sin(TIME * 21.0 + own) * 0.008 * step(1.0, v.y);
	} else if (act == 11) {
		float fallen = clamp(phase, 0.0, 1.0);
		raise_arms(v, fallen * 1.1, side);
		tip(v, n, -fallen * fallen * 1.5, 0.0);
		v.y += 0.14 * fallen;
	} else if (act == 12) {
		raise_arms(v, 2.6, side);
	} else if (act == 13) {
		raise_arms(v, 1.35 + 0.35 * sin(TIME * 3.4 + own), side);
		swing_limbs(v, 0.5 * sin(TIME * 5.0 + own), 0.0, side);
	} else if (act == 14) {
		float stroke = TIME * 4.2 + own + side * 1.57;
		if (abs(v.x) > 0.205 && v.y > HIP - 0.1 && v.y < SHOULDER) {
			vec2 arm = turn(vec2(v.z, v.y - SHOULDER), stroke);
			v.z = arm.x;
			v.y = arm.y + SHOULDER;
		}
		swing_limbs(v, 0.28 * sin(TIME * 9.0 + own), 0.0, side);
		tip(v, n, 1.45, 0.9);
	} else if (act == 15) {
		reach(v, 0.72 + 0.08 * sin(TIME * 2.6 + own), side, 0.26);
		tip(v, n, -0.05 - 0.22 * phase + 0.05 * phase * sin(TIME * 9.0), 0.0);
	} else if (act == 16) {
		raise_arms(v, 2.3, side);
		crouch(v, 0.46);
		v.z -= max(v.y - 0.5, 0.0) * 0.35;
	} else if (act == 17) {
		if (side > 0.0) {
			reach(v, 0.85, side, 0.1);
		}
	} else if (act == 18) {
		reach(v, 0.55 + 0.35 * sin(TIME * 3.0 + own), side, 0.12);
		crouch(v, 0.48);
	} else if (act == 19) {
		float kick = pow(max(sin(phase * PI), 0.0), 2.0);
		if (v.y < HIP && side > 0.0) {
			vec2 leg = turn(vec2(v.z, v.y - HIP), -1.35 * kick);
			v.z = leg.x;
			v.y = leg.y + HIP;
		}
		tip(v, n, -0.2 * kick, 0.0);
	} else if (act == 20) {
		reach(v, 1.0, side, 0.28);
		crouch(v, 0.40);
	} else if (act == 21) {
		swing_limbs(v, 0.4 * sin(phase), 0.0, side);
		reach(v, 0.9 + 0.5 * sin(phase) * side, side, 0.05);
		tip(v, n, 1.25, 0.35);
		v.y -= 0.02;
	}
}

void vertex() {
	int act = fixed_act >= 0 ? fixed_act : int(INSTANCE_CUSTOM.y + 0.5);
	float own = fract(sin(dot(MODEL_MATRIX[3].xz, vec2(12.98, 78.23))) * 437.5) * TAU;
	float side = sign(VERTEX.x);
	if (act == 0) {
		VERTEX.x += sin(TIME * 0.8 + own) * 0.012 * VERTEX.y;
	} else if (act == 1 || act == 2) {
		float stride = sin(INSTANCE_CUSTOM.x);
		swing_limbs(VERTEX, stride * (act == 2 ? 0.8 : 0.55), stride * (act == 2 ? 0.9 : 0.45), side);
		VERTEX.y += abs(cos(INSTANCE_CUSTOM.x)) * (act == 2 ? 0.08 : 0.03);
	} else if (act == 3) {
		float open = 0.5 - 0.5 * cos(TIME * 6.0 + own * 0.12);
		raise_arms(VERTEX, open * 2.6, side);
		if (VERTEX.y < HIP) {
			VERTEX.x += side * (HIP - VERTEX.y) * open * 0.45;
		}
		VERTEX.y += abs(sin(TIME * 6.0 + own * 0.12)) * 0.10;
	} else if (act == 4) {
		float dip = 0.5 + 0.5 * sin(TIME * 2.6 + own * 0.2);
		if (abs(VERTEX.x) > 0.205 && VERTEX.y < SHOULDER && VERTEX.y > HIP - 0.1) {
			float down = SHOULDER - VERTEX.y;
			VERTEX.y = SHOULDER - 0.05 + VERTEX.z;
			VERTEX.z = down * (0.55 + 0.45 * dip);
		}
		vec2 flat_out = vec2(VERTEX.y, VERTEX.z);
		VERTEX.y = 0.20 + 0.42 * (0.35 + 0.65 * dip) * clamp(flat_out.x / SHOULDER, 0.0, 1.2) - flat_out.y;
		VERTEX.z = -flat_out.x + 0.8;
		NORMAL = vec3(NORMAL.x, -NORMAL.z, -NORMAL.y);
	} else if (act == 5) {
		float down = 0.5 - 0.5 * cos(TIME * 2.4 + own * 0.3);
		raise_arms(VERTEX, down * 1.5, side);
		crouch(VERTEX, down * 0.42);
	} else if (act == 6) {
		float beat = TIME * 6.6;
		raise_arms(VERTEX, 1.6 + sin(beat * 0.5 + own) * 1.0, side);
		VERTEX.x += sin(beat * 0.5 + own) * 0.10 * smoothstep(0.1, 1.2, VERTEX.y);
		crouch(VERTEX, 0.05 + 0.05 * sin(beat));
		vec2 spin = turn(VERTEX.xz, sin(TIME * 0.7 + own) * 0.9);
		VERTEX.xz = spin;
	} else if (act == 7 && VERTEX.x > 0.205 && VERTEX.y < SHOULDER && VERTEX.y > HIP - 0.1) {
		float along = SHOULDER - VERTEX.y;
		VERTEX.x = 0.24 + (along < 0.3 ? along * 0.9 : 0.54 - along * 0.9);
		VERTEX.y = 1.42 + (along < 0.3 ? 0.0 : (along - 0.3) * 0.8);
		VERTEX.z += 0.06;
	} else if (act >= 10) {
		event_acts(act, VERTEX, NORMAL, INSTANCE_CUSTOM.x, side, own);
	}
}

void fragment() {
	ALBEDO = COLOR.rgb * tint;
	ROUGHNESS = 0.85;
}
