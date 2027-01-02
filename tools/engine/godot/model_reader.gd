extends RefCounted
## Reads the models folder while the program runs. A thread of its own opens one file after another, and models.gd picks up
## what is ready whenever it has a moment, so a folder of hundreds holds nobody up.

const ModelFile := preload("res://model_file.gd")
const ShopFile := preload("res://shop_file.gd")
const LiveFile := preload("res://live_file.gd")
const ShopPaints := preload("res://shop_paints.gd")

var left := 0          # files still to come
var shop: ShopPaints          # the pictures and materials our own files share
var worker: Thread
var lock := Mutex.new()
var ready: Array = []          # [file name, what was in it or null]
var halted := false


func start(folder: String, titles: Array) -> void:
	stop()
	halted = false
	left = titles.size()
	shop = ShopPaints.new(folder)
	worker = Thread.new()
	worker.start(_read.bind(folder, titles))


## The next one that has been read, or nothing.
func take() -> Array:
	lock.lock()
	var one: Array = ready.pop_front() if ready else []
	lock.unlock()
	left -= 1 if one else 0
	return one


## Ends the thread. It may be waiting for the drawing side to answer, so that is kept going until it has ended.
func stop() -> void:
	halted = true
	while worker and worker.is_alive():
		RenderingServer.force_sync()
		OS.delay_msec(2)
	if worker and worker.is_started():
		worker.wait_to_finish()
	worker = null
	ready.clear()
	left = 0


func _read(folder: String, titles: Array) -> void:
	for title: String in titles:
		if halted:
			return
		var file = _open(folder.path_join(title))
		lock.lock()
		ready.append([title, file])
		lock.unlock()


## A file from our own shop is read one way and everything else another.
func _open(path: String):
	var data := FileAccess.get_file_as_bytes(path)
	var doc := ShopFile.told(data)
	if doc:
		var ours := LiveFile.new() if LiveFile.live(path) else ShopFile.new()
		return ours if ours.open(data, doc, shop) else null
	var file := ModelFile.new()
	return file if file.read(path) else null
