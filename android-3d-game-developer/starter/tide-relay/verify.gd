extends SceneTree

var scene
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func check(condition: bool, tag: String) -> void:
	if not condition:
		failures += 1
		push_error(tag)

func walk(points: Array) -> void:
	for dest in points:
		for i in 240:
			var diff: Vector2 = dest - Vector2(scene.pilot.position.x,scene.pilot.position.z)
			if diff.length() < .1 or scene.phase >= scene.Phase.WON:
				break
			scene.stick = diff.normalized()
			await physics_frame
	scene.stick = Vector2.ZERO

func run() -> void:
	scene = load("res://Main.tscn").instantiate()
	root.add_child(scene)
	await physics_frame
	scene.restart()
	var down := InputEventScreenTouch.new()
	down.index = 2
	down.pressed = true
	scene._unhandled_input(down)
	var drag := InputEventScreenDrag.new()
	drag.index = 3
	drag.position = Vector2(90,0)
	scene._input(drag)
	check(scene.stick == Vector2.ZERO,"unrelated finger")
	drag.index = 2
	scene._input(drag)
	check(scene.stick == Vector2.RIGHT,"captured finger")
	scene.toggle_pause()
	check(scene.finger == -1 and scene.stick == Vector2.ZERO,"pause clears input")
	var t: float = scene.remaining
	await physics_frame
	check(t == scene.remaining,"paused timer")
	scene.toggle_pause()
	await walk([Vector2(-7,1.3), Vector2(0,1.3), Vector2(0,-1.3), Vector2(7,-1.3), Vector2(7,-2)])
	check(scene.phase == scene.Phase.RETURN,"real physics route to radio")
	await walk([Vector2(7,-1.3),Vector2(0,-1.3),Vector2(0,1.3),Vector2(-7,1.3),Vector2(-7,2)])
	check(scene.phase == scene.Phase.WON,"return to dock")
	scene.restart()
	scene.remaining = 0.001
	await physics_frame
	check(scene.phase == scene.Phase.LOST,"timeout")
	scene.restart()
	await walk([Vector2(-7,8)])
	check(scene.phase == scene.Phase.LOST,"fall")
	scene.restart()
	check(scene.phase == scene.Phase.OUTBOUND and scene.goal.visible,"retry")
	print("TIDE_RELAY failures=",failures)
	quit(1 if failures else 0)
