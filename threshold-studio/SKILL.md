---
name: threshold-studio
description: "Design, build and verify immersive walk-in websites, scroll-driven film sequences, 360-degree panorama tours and spatial storytelling for venues, architecture, shops and exhibitions. Use for guided flythroughs, interactive hotspots, branching visitor journeys or cinematic landing pages."
---

# Threshold Studio

Deliver an original, usable website that lets a visitor move through a place and act on what they find. Use the executable builder for a first working version. Adapt its source or the host project when the brief goes beyond the bundled formats. Keep the user's stack, visual identity and established components.

## Establish the route

1. Inspect the existing code, content, confirmed links, media rights, intended device and accessibility needs. Identify the visitor's one most important decision. For a venue it might be choosing a room before requesting a tour. For an exhibition it might be saving works for a visit.
2. Decide what the visitor should know after five seconds. Put the purpose on the first screen. Keep a visible route to the final action for people who skip the motion. Leave fictional content flagged as a sample. Ask for facts you cannot infer only when they block the work.
3. Plan two to eight stops. For each, record a stable ID, position, landmark, visible text, one discoverable detail, optional alternate destinations and a reason to keep moving. Include a return route. Write a one-line test for the final user outcome.
4. Match the motion to the available material. Choose one of the separate reference projects below. Read its brief and project JSON, then change the story, composition and interactions for this project. Avoid publishing the sample identity or an unverified rendering of a real place.

## Original references

These are independent studies in [irfanpc420/threshold-studio](https://github.com/irfanpc420/threshold-studio). Each link opens an editable source folder with a prompt, screenshots and browser evidence. Use [the pinned index](references/studies.json) and the importer in [setup](README.md) for the tested revisions.

| Study | Choose it for | Implementation |
| --- | --- | --- |
| [Vesper](https://github.com/irfanpc420/threshold-studio/tree/main/vesper) | A route from a dark threshold to a bright destination | Perspective projection of procedural architecture |
| [Meridian](https://github.com/irfanpc420/threshold-studio/tree/main/meridian) | Several viewpoints with a choice of direction | Equirectangular panorama projection and horizontal drag |
| [Phase](https://github.com/irfanpc420/threshold-studio/tree/main/phase) | A continuous filmed journey with pauses for reading | Two frame sizes, bounded decoded image references and scroll-to-time mapping |
| [Aphelion](https://github.com/irfanpc420/threshold-studio/tree/main/aphelion) | One central object approached in stages | Layered orbital motion, occlusion and changing scale |
| [Pelagia](https://github.com/irfanpc420/threshold-studio/tree/main/pelagia) | Vertical depth, exhibitions and field guides | Procedural depth layers and reversible articulated movement |

## Build the experience

- Follow [authoring and data contracts](references/authoring.md) for routes, camera timing, footage, projection, integration and audience-specific interactions. Use the included [architecture project](examples/case.json) when an offline concept is appropriate.
- Run the plan check before processing media. Build into a fresh folder. Preserve the original assets, route JSON and existing edits. Keep text and controls in semantic HTML. Separate editable copy from drawing code.
- If the visitor needs true free movement, measured 3D geometry or per-object picking, switch to a real scene engine in the host project. Retain stable stop IDs, deep links and an HTML alternative. The included projections provide guided viewpoints.
- For a real booking, sale or inquiry, connect only the confirmed destination. Verify the intended URL and what it promises. A saved stop is a local bookmark. Never report a transaction from a click or a downloaded list.
- Work from trusted local assets. Avoid uploading the user's footage without permission. Preserve any required licenses. Avoid extra third-party scripts or remote tracking by default.

## Prove the result

Run [the review tool](scripts/review.py) on the generated folder. Follow [the acceptance checklist](references/acceptance.md). Inspect the actual images at every stop. Test a meaningful route manually including an alternate path, reverse movement and closing a detail. Validate unavailable media, reduced motion, a fresh deep link and the end action. Resolve failures in the source and rebuild. Avoid overstating coverage when the host lacks a browser, network or physical device.

Return the runnable site, editable project and optional media, reference links, build and review commands, actual results, remaining placeholders and any deployment prerequisites. Keep publication separate from a local preview.

## Rehearse alternate tour routes

Use `shortcuts.routes` to replay the fewest explicit path choices from the entrance. Check the visited stop, focus and back navigation at each hop. A stop listed in `outside_shortcuts` may still be reachable by normal scrolling. Verify the primary call to action by both routes.

Run the [decision tests](tests/test_decision.py) with `python3 -B -m unittest discover -s tests -p test_decision.py -v` from this skill directory.

## Local exercise

Review the example entrance shortcuts and add a direct route to the stop outside their graph in a temporary copy.

**Expected evidence** · Opening initially requires another navigation mode. Confirm a two-stop shortcut from threshold after editing and preserve the return path from terrace.
