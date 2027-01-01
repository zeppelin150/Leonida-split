extends Node3D
## The street front of Banco Guardia: whole, with its windows shot out, or in ruins. Repaired at five the next morning.

var stage
var info: Dictionary
var whole: MeshInstance3D
var ruined: MeshInstance3D
var panes: Array[MeshInstance3D] = []
var mess: Array = []
var hurt := 0.0          # the hour it was damaged, or 0


func fill(data: Dictionary, director) -> void:
	info = data
	stage = director
	var at := _at(data.front.at)
	var yaw := -deg_to_rad(data.front.heading)
	whole = stage.piece("event-bank_front-0", at, yaw, true)
	ruined = stage.piece("event-bank_front-1", at, yaw, true)
	for one in data.panes + [data.door]:
		panes.append(stage.piece(one.title, _at(one.at), yaw, true))
	mend()


func _at(p: Array) -> Vector3:
	return Vector3(p[0], p[2], -p[1])


func _show(node: MeshInstance3D, on: bool) -> void:
	node.visible = on
	node.get_child(0).get_child(0).disabled = not on


func mend() -> void:
	hurt = 0.0
	_show(whole, true)
	_show(ruined, false)
	for pane in panes:
		_show(pane, true)
	for thing in mess:
		thing.queue_free()
	mess.clear()


func left() -> Array:
	return panes.filter(func(pane): return pane.visible)


## Shatters one window. Returns where it was.
func smash(pane: MeshInstance3D) -> Vector3:
	_show(pane, false)
	hurt = stage.hours
	mess.append(stage.piece("event-shards-0", pane.position + pane.basis * Vector3(0, -pane.position.y + whole.position.y + 0.14, -1.6), pane.rotation.y))
	stage.sounds.play("glass", pane.position, 2.0)
	for i in 10:
		stage.puffs.puff(pane.position + pane.basis * Vector3(randf_range(-1.4, 1.4), randf_range(0.2, 3.0), 0), pane.basis * Vector3(randf_range(-1, 1), 1.0, -randf_range(1, 4)), Color(0.75, 0.9, 0.92, 0.7), 0.7, 0.12, 0.05, Vector3(-9, 0.2, 0.5))
	return pane.position


## Whoever looks out of the hall looks through the door, so its glass has to go first.
func clear_door() -> void:
	if panes[-1].visible:
		smash(panes[-1])


func wreck() -> void:
	hurt = stage.hours
	for pane in left():
		smash(pane)
	_show(whole, false)
	_show(ruined, true)
	for x in [-5.6, -1.0, 4.4]:
		mess.append(stage.piece("event-rubble-0", whole.position + whole.basis * Vector3(x, 0.05, -11.6 - absf(x) * 0.1), whole.rotation.y + x))


func move(hours: float) -> void:
	if hurt > 0.0 and int((hours - 5.0) / 24.0) > int((hurt - 5.0) / 24.0):
		mend()
