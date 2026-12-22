# Realism and game feel

## Example vertical slice · Ridge Rescue

Create an original mountain rescue game. Start at a ranger post, locate a radio beacon by sound and light, carry a medical kit across a wet rock shelf and return before the storm closes the route. Build a safe switchback and a faster exposed crossing. Let wind affect footing only after a visible and audible warning. A fall returns the player to a stable checkpoint. Use this example only when the user leaves the concept open.

Model the loop as Ready → Exploring → Carrying → Rescued or Failed. Pause suspends the current state. Only one transition owns each reward. Store the checkpoint ID, objective phase and remaining time in a versioned save. Restore at a verified unblocked position. Test reaching the beacon twice, falling while carrying, pause during a gust and restarting after victory.

## Locomotion and camera

- Work in physical scale. Verify a doorway and character height against the engine units. Derive horizontal forward from the camera projected onto the ground. Normalize diagonal input after applying a radial dead zone. Approach desired velocity by at most acceleration × physics delta each tick.
- Let the physics solver handle slopes and collision. Define walkable slope, step height and air control independently. For a desired jump height h and gravity magnitude g, launch speed is sqrt(2gh). Test low ceilings, stairs, ledges and moving platforms. Use swept collision for thin obstacles at speed.
- Assign each finger an owner at touch-down. Track pointer IDs through movement and release. Route UI first, then left-stick movement and right-side look. Clear on cancellation or backgrounding. Scale drag by viewport size. Avoid multiplying an already accumulated touch displacement by delta time.
- Sphere cast from shoulder pivot to desired camera position, excluding the player. Pull in on collision and ease out with weight 1 − exp(−k × dt). Reset smoothing on teleport. Clamp pitch and offer camera shake reduction.
- Match stride speed to displacement. Choose one movement authority for root motion. Blend starts, turns, stops and landings. Use foot contacts and pelvis correction on uneven ground. Disable distant IK when its effect is invisible.

## Surface and lighting pass

Pick a coherent time of day, dominant light direction and exposure. Start with a neutral gray sphere and a chrome sphere. Compare roughness response under direct light and shadow before grading. Use sRGB for base color and linear data for masks. Verify tangent-space normal convention, UV density, real dimensions and mipmaps. Keep nonmetal surfaces dielectric. Wet stone should show changed roughness and controlled reflections.

Bake static indirect light when supported. Give moving characters probes or appropriate ambient fill. Prioritize a short-range key shadow, contact grounding and readable silhouettes before costly screen effects. Build LODs around projected size with hysteresis. Use simple collision proxies. Test thin foliage for alpha overdraw, seams in baked UVs, shadow popping and texture shimmer while walking.

Layer near footsteps by surface, distant wind by exposure and a directional beacon. Limit simultaneous voices and pool recurring effects. Preserve gameplay cues in low quality mode. Keep HUD elements inside safe areas, allow left-handed layouts and test readability against bright sky and dark terrain.
