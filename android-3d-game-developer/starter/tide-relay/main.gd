extends Node3D

enum Phase { OUTBOUND, RETURN, WON, LOST }
const HOME := Vector3(-7, 0, 2)
const RADIO := Vector3(7, 0, -2)
const LIMIT := 42.0
var phase := Phase.OUTBOUND
var remaining := LIMIT
var pilot := CharacterBody3D.new()
var goal := Node3D.new()
var hud := Label.new()
var instructions := Label.new()
var pause_button := Button.new()
var finger := -1
var origin := Vector2.ZERO
var stick := Vector2.ZERO
var paused := false
var camera := Camera3D.new()

func block(parent: Node3D, pos: Vector3, size: Vector3, tint: String, solid := false) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	piece.mesh = box
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(tint)
	mat.roughness = 0.78
	piece.material_override = mat
	parent.add_child(piece)
	piece.position = pos
	if solid:
		var body := StaticBody3D.new()
		var hit := CollisionShape3D.new()
		hit.shape = BoxShape3D.new()
		hit.shape.size = size
		body.add_child(hit)
		piece.add_child(body)
	return piece

func dock(x: float, z: float) -> void:
	block(self, Vector3(x, -0.36, z), Vector3(4.4, 0.72, 4.4), "be9873", true)
	for i in [-1, 1]:
		for j in [-1, 1]:
			block(self, Vector3(x+i*1.98, -0.6, z+j*1.98), Vector3(.22, 2.1, .22), "694e43")
	for k in range(-3,4):
		block(self, Vector3(x+k*.55,.005,z), Vector3(.024,.01,4.35), "876853")

func _ready() -> void:
	add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.position = Vector3(0, 17, 11)
	camera.look_at(Vector3.ZERO)
	var sun := DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees = Vector3(-55, -35, 0)
	sun.light_energy = .47
	sun.shadow_enabled = true
	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("dceaff")
	world.environment.ambient_light_energy = 0.29
	add_child(world)
	block(self, Vector3(0,-1.25,0), Vector3(80,.2,60), "16677b")
	var rng := RandomNumberGenerator.new()
	rng.seed = 17
	for i in 90:
		block(self, Vector3(rng.randf_range(-14,14), -1.136, rng.randf_range(-10,10)), Vector3(rng.randf_range(.15,.95),.015,.041), "55b5c2")
	dock(-7,2)
	dock(0,0)
	dock(7,-2)
	for side in [-1,1]:
		var bridge := Vector3(side*3.5,-.13,-side*1.3)
		block(self, bridge, Vector3(2.65,.26,1.65), "edc687", true)
		for edge in [-1,1]:
			block(self, bridge+Vector3(0,.14,edge*.76), Vector3(2.63,.04,.1), "ff7538")
	for i in [-1,1]:
		var boat := Node3D.new()
		add_child(boat)
		boat.position = Vector3(i*5.4,-1.05,i*4.18)
		boat.rotation.y = i*0.28
		block(boat,Vector3.ZERO,Vector3(2.9,.47,1.15),"1b3450")
		block(boat,Vector3.UP*.29,Vector3(2.8,.18,1.08),"f66a40")
		block(boat,Vector3(-.4,.61,0),Vector3(1.12,.62,.94),"fce4c1")
		block(boat,Vector3(-.4,.68,0),Vector3(1.14,.3,.96),"213e50")
		block(boat,Vector3(-.4,1,0),Vector3(1.28,.12,1.08),"eceedd")
		block(boat,Vector3(-.63,1.28,0),Vector3(.065,.58,.065),"172f45")
		for j in 3:
			block(boat,Vector3(-1.9-j*.51,-.08,0),Vector3(.32,.025,.6-j*.14),"c5f6ec")
		var buoy := Node3D.new()
		add_child(buoy)
		buoy.position = Vector3(2.7*i,-1.1,3*i)
		block(buoy,Vector3.ZERO,Vector3(.53,.25,.53),"1e3746")
		block(buoy,Vector3.UP*.46,Vector3(.28,.85,.28),"f85928")
		block(buoy,Vector3.UP*.5,Vector3(.29,.18,.29),"fff1be")
		block(buoy,Vector3.UP*.94,Vector3(.13,.16,.13),"ffda53")
	add_child(pilot)
	var shape := CollisionShape3D.new()
	shape.shape = BoxShape3D.new()
	shape.shape.size = Vector3(.5,1.1,.5)
	shape.position.y = .55
	pilot.add_child(shape)
	block(pilot, Vector3(0,.52,0), Vector3(.62,.75,.54), "ff582e")
	block(pilot, Vector3(0,1.08,0), Vector3(.64,.52,.6), "ffefd2")
	block(pilot, Vector3(0,1.1,.31), Vector3(.52,.19,.05), "163448")
	for side in [-1,1]:
		block(pilot, Vector3(.17*side,.1,0), Vector3(.22,.2,.36), "222f47")
	block(pilot,Vector3(0,1.39,0),Vector3(.72,.19,.76),"ffbb27")
	for i in [-1,1]:
		block(pilot,Vector3(.39*i,.67,0),Vector3(.17,.46,.4),"304961")
	add_child(goal)
	block(goal, Vector3.ZERO, Vector3(.64,.64,.64), "73ffd5")
	block(goal, Vector3.ZERO, Vector3(.67,.13,.67), "183a51")
	block(goal,Vector3(.21,.49,0),Vector3(.07,.5,.07),"1b3248")
	block(goal,Vector3(.21,.76,0),Vector3(.11,.1,.11),"ef4528")
	block(goal,Vector3(0,.32,0),Vector3(.41,.04,.35),"163448")
	for i in [-1,1]:
		block(goal,Vector3(.13*i,1.42,0),Vector3(.37,.095,.11),"f55223").rotation.z = i*.68
	var ui := CanvasLayer.new()
	add_child(ui)
	for label in [hud,instructions]:
		ui.add_child(label)
		label.add_theme_font_size_override("font_size", 22)
		label.add_theme_constant_override("outline_size", 6)
		label.add_theme_color_override("font_outline_color", Color("143548"))
	hud.position = Vector2(32,24)
	ui.add_child(pause_button)
	pause_button.pressed.connect(toggle_pause)
	var retry := Button.new()
	ui.add_child(retry)
	retry.text = "Restart"
	retry.pressed.connect(restart)
	for button in [pause_button, retry]:
		button.custom_minimum_size = Vector2(114,54)
		button.add_theme_font_size_override("font_size", 18)
		button.focus_mode = Control.FOCUS_NONE
		button.set_anchors_preset(Control.PRESET_TOP_RIGHT)
		button.position = Vector2(get_viewport().get_visible_rect().size.x - (268 if button == pause_button else 146),18)
	instructions.set_anchors_preset(Control.PRESET_BOTTOM_LEFT)
	instructions.position = Vector2(32,get_viewport().get_visible_rect().size.y-60)
	restart()

func release_stick() -> void:
	stick = Vector2.ZERO
	finger = -1

func restart() -> void:
	release_stick()
	remaining = LIMIT
	phase = Phase.OUTBOUND
	paused = false
	pilot.position = HOME + Vector3.UP * .06
	pilot.velocity = Vector3.ZERO
	goal.position = RADIO + Vector3.UP
	goal.visible = true

func toggle_pause() -> void:
	release_stick()
	if phase < Phase.WON:
		paused = not paused

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		release_stick()
		paused = true

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		toggle_pause()
	if event is InputEventScreenTouch and event.index == finger and (not event.pressed or event.canceled):
		release_stick()
	if event is InputEventScreenDrag and event.index == finger:
		stick = ((event.position-origin)/86.0).limit_length()

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventScreenTouch and event.pressed and not event.canceled and finger < 0 and not paused:
		finger = event.index
		origin = event.position

func _physics_process(dt: float) -> void:
	var keys := Vector2(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)), float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
	step(dt, (keys + stick).limit_length())

func step(dt: float, motion: Vector2) -> void:
	if paused or phase >= Phase.WON:
		return
	remaining = maxf(0, remaining - dt)
	if remaining <= 0:
		phase = Phase.LOST
		return
	var speed := 3.3 if phase == Phase.RETURN else 4.5
	pilot.velocity = Vector3(motion.x*speed, pilot.velocity.y - 20*dt, motion.y*speed)
	pilot.move_and_slide()
	if pilot.position.y < -1.4:
		phase = Phase.LOST
	elif pilot.is_on_floor() and pilot.position.distance_to(goal.position - Vector3.UP) < .94:
		if phase == Phase.OUTBOUND:
			phase = Phase.RETURN
			goal.position = HOME + Vector3.UP
		else:
			phase = Phase.WON
			goal.visible = false

func _process(dt: float) -> void:
	var viewport := get_viewport().get_visible_rect().size
	camera.size = maxf(13, 21.0*viewport.y/viewport.x)
	if not paused:
		goal.rotate_y(dt*1.6)
	pause_button.text = "Resume" if paused else "Pause"
	hud.text = "TIDE RELAY     /     %02d s" % ceili(remaining)
	instructions.text = "Paused" if paused else [
		"Drag or use WASD   /   Cross the two bridges to collect the radio",
		"Radio recovered   /   Return to the starting dock",
		"Signal restored!   /   Restart to play again",
		"Signal lost   /   Tap Restart to retry"][phase]
