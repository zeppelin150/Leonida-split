extends Node3D
## Colored lights and an original four-bar loop at the sunset dance floor and the boat parties.

const RATE := 22050
const COLOURS := [Color(1.0, 0.15, 0.5), Color(0.15, 0.7, 1.0), Color(1.0, 0.75, 0.15), Color(0.55, 0.2, 1.0)]

static var loop: AudioStreamWAV
var lights: Array[OmniLight3D] = []
var sound := AudioStreamPlayer3D.new()


func _ready() -> void:
	for i in 4:
		var light := OmniLight3D.new()
		light.light_color = COLOURS[i]
		light.omni_range = 14.0
		light.position = Vector3(5.0 if i % 2 else -5.0, 4.2, 5.0 if i < 2 else -5.0)
		add_child(light)
		lights.append(light)
	if loop == null:
		loop = _loop()
	sound.stream = loop
	sound.unit_size = 9.0
	sound.max_distance = 260.0
	sound.position.y = 3.0
	add_child(sound)


func move(open: bool, night: float) -> void:
	if open != sound.playing:
		sound.playing = open
	for i in 4:
		lights[i].visible = open
		lights[i].light_energy = (0.6 + 2.6 * night) * (0.5 + 0.5 * sin(Time.get_ticks_msec() * 0.0066 + i * 1.6))


## 126 beats a minute: kick, off-beat hat, a bass line and a soft chord stab.
func _loop() -> AudioStreamWAV:
	var beat := int(RATE * 60.0 / 126.0)
	var bytes := PackedByteArray()
	bytes.resize(beat * 16 * 2)
	var bass := [45, 45, 48, 45, 43, 43, 40, 43]
	var dice := RandomNumberGenerator.new()
	for n in beat * 16:
		var t := float(n % beat) / RATE
		var half := float(n % (beat / 2)) / RATE
		var step := n / (beat / 2)
		var value := sin(TAU * (48.0 * t + 9.0 * (1.0 - exp(-t * 28.0)))) * exp(-t * 9.0) * 0.62
		if step % 2 == 1:
			value += dice.randf_range(-1.0, 1.0) * exp(-half * 55.0) * 0.16
			value += _saw(_pitch(bass[(step / 2) % 8]) * half) * exp(-half * 7.0) * 0.20
		if step % 8 == 3 or step % 8 == 6:
			for note in [69, 72, 76]:
				value += _saw(_pitch(note) * half) * exp(-half * 10.0) * 0.05
		bytes.encode_s16(n * 2, int(clampf(value, -1.0, 1.0) * 30000.0))
	var wav := AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = RATE
	wav.data = bytes
	wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
	wav.loop_end = beat * 16
	return wav


func _pitch(note: int) -> float:
	return 440.0 * pow(2.0, (note - 69) / 12.0)


func _saw(phase: float) -> float:
	return 2.0 * fposmod(phase, 1.0) - 1.0
