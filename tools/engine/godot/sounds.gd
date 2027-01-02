extends Node3D
## Every sound the events and the weather need, worked out from noise and sine waves when first asked for.

const RATE := 22050
const VOICES := 26

var made := {}
var voices: Array[AudioStreamPlayer3D] = []
var turn := 0
var dice := RandomNumberGenerator.new()


func _ready() -> void:
	dice.seed = 3
	for i in VOICES:
		var voice := AudioStreamPlayer3D.new()
		voice.max_distance = 1400.0
		add_child(voice)
		voices.append(voice)


## Plays a short sound at a place. Loud ones carry further.
func play(title: String, at: Vector3, loud := 1.0, pitch := 1.0) -> void:
	var voice := voices[turn]
	turn = (turn + 1) % VOICES
	voice.stream = _sound(title)
	voice.position = at
	voice.unit_size = 14.0 * loud
	voice.pitch_scale = pitch * dice.randf_range(0.94, 1.06)
	voice.play()


## A sound that goes on until its player is freed: a siren, an alarm, rotors, jet engines, fire.
func hum(title: String, loud := 1.0) -> AudioStreamPlayer3D:
	var voice := AudioStreamPlayer3D.new()
	voice.stream = _sound(title)
	voice.unit_size = 14.0 * loud
	voice.max_distance = 1800.0
	voice.autoplay = true
	add_child(voice)
	return voice


func _sound(title: String) -> AudioStreamWAV:
	if not made.has(title):
		made[title] = call("_" + title)
	return made[title]


func _wave(samples: PackedFloat32Array, looped := false) -> AudioStreamWAV:
	var bytes := PackedByteArray()
	bytes.resize(samples.size() * 2)
	for n in samples.size():
		bytes.encode_s16(n * 2, int(clampf(samples[n], -1.0, 1.0) * 31000.0))
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = RATE
	wav.data = bytes
	if looped:
		wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
		wav.loop_end = samples.size()
	return wav


## Noise with an edge that softens: seconds long, how fast it dies away, how dull it is (0 bright, 1 dull).
func _burst(seconds: float, dies: float, dull: float, thump := 0.0, low := 60.0) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(int(RATE * seconds))
	var held := 0.0
	for n in out.size():
		var t := float(n) / RATE
		held = lerpf(dice.randf_range(-1.0, 1.0), held, dull)
		out[n] = held * exp(-t * dies) * (1.0 + dull * 2.0) + sin(TAU * low * t * exp(-t * 3.0)) * exp(-t * dies * 0.5) * thump
	return out


func _shot() -> AudioStreamWAV:
	return _wave(_burst(0.28, 24.0, 0.35, 0.6, 130.0))


func _cannon() -> AudioStreamWAV:
	return _wave(_burst(0.6, 9.0, 0.72, 1.0, 70.0))


func _blast() -> AudioStreamWAV:
	return _wave(_burst(2.6, 2.0, 0.93, 1.1, 42.0))


func _thud() -> AudioStreamWAV:
	return _wave(_burst(0.25, 22.0, 0.9, 0.9, 80.0))


func _splash() -> AudioStreamWAV:
	return _wave(_burst(1.5, 3.4, 0.55, 0.3, 60.0))


func _thunder() -> AudioStreamWAV:
	var out := _burst(4.5, 0.9, 0.97, 0.9, 34.0)
	for n in out.size():
		out[n] *= 1.6 + 0.6 * sin(n * 0.0011) * sin(n * 0.00037)
	return _wave(out)


func _glass() -> AudioStreamWAV:
	var out := _burst(0.9, 6.0, 0.05)
	for tone in 14:
		var pitch := dice.randf_range(2300.0, 6200.0)
		var starts := int(dice.randf() * 0.4 * RATE)
		for n in range(starts, out.size()):
			out[n] += sin(TAU * pitch * n / RATE) * exp(-float(n - starts) / RATE * 16.0) * 0.12
	return _wave(out)


func _tones(seconds: float, tone: Callable) -> AudioStreamWAV:
	var out := PackedFloat32Array()
	out.resize(int(RATE * seconds))
	var angle := 0.0
	for n in out.size():
		angle += TAU * float(tone.call(float(n) / RATE)) / RATE
		out[n] = clampf(sin(angle) * 1.6, -1.0, 1.0) * 0.42
	return _wave(out, true)


func _siren() -> AudioStreamWAV:
	return _tones(3.0, func(t): return 950.0 - 420.0 * cos(TAU * t / 3.0))


func _alarm() -> AudioStreamWAV:
	var out := PackedFloat32Array()
	out.resize(RATE / 6 * 6)
	for n in out.size():
		var t := float(n % (RATE / 12)) / RATE
		out[n] = (sin(TAU * 2100.0 * t) + sin(TAU * 3170.0 * t) * 0.6) * exp(-t * 26.0) * 0.5
	return _wave(out, true)


func _horn() -> AudioStreamWAV:
	var out := PackedFloat32Array()
	out.resize(int(RATE * 1.6))
	for n in out.size():
		var t := float(n) / RATE
		out[n] = (fposmod(t * 146.0, 1.0) + fposmod(t * 184.0, 1.0) - 1.0) * 0.34 * smoothstep(0.0, 0.08, t) * (1.0 - smoothstep(1.3, 1.6, t))
	return _wave(out)


func _loop_noise(seconds: float, dull: float, shape: Callable) -> AudioStreamWAV:
	var out := PackedFloat32Array()
	out.resize(int(RATE * seconds))
	var held := 0.0
	for n in out.size():
		held = lerpf(dice.randf_range(-1.0, 1.0), held, dull)
		out[n] = held * (1.0 + dull * 3.0) * float(shape.call(float(n) / RATE))
	return _wave(out, true)


func _rotor() -> AudioStreamWAV:
	return _loop_noise(1.0, 0.86, func(t): return pow(1.0 - fposmod(t * 11.0, 1.0), 2.0) * 0.55)


func _jet() -> AudioStreamWAV:
	return _loop_noise(2.0, 0.55, func(t): return 0.24 + 0.03 * sin(TAU * t * 2.0))


func _fire() -> AudioStreamWAV:
	return _loop_noise(2.0, 0.8, func(t): return 0.16 + 0.10 * absf(sin(TAU * t * 3.0) * sin(TAU * t * 7.5)))


func _rain() -> AudioStreamWAV:
	return _loop_noise(2.0, 0.3, func(_t): return 0.13)


func _engine() -> AudioStreamWAV:
	return _tones(1.0, func(t): return 62.0 + 5.0 * sin(TAU * t * 4.0))


## A big diesel: a knock for every cylinder over a low growl.
func _diesel() -> AudioStreamWAV:
	return _loop_noise(1.0, 0.90, func(t): return 0.16 + 0.30 * pow(1.0 - fposmod(t * 24.0, 1.0), 3.0) * (1.0 + 0.3 * sin(TAU * t * 4.0)))


## An electric motor: two quiet tones.
func _motor() -> AudioStreamWAV:
	var out := PackedFloat32Array()
	out.resize(RATE)
	for n in out.size():
		out[n] = (sin(TAU * 220.0 * n / RATE) + 0.5 * sin(TAU * 441.0 * n / RATE)) * 0.06
	return _wave(out, true)


## Water along a hull.
func _wash() -> AudioStreamWAV:
	return _loop_noise(2.0, 0.6, func(t): return 0.13 + 0.04 * sin(TAU * t * 1.5))


func _click() -> AudioStreamWAV:
	return _wave(_burst(0.05, 120.0, 0.2, 0.3, 900.0))
