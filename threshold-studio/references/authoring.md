# Authoring a spatial site

## Choreography

Pick a physical anchor that stays in view across two successive stops, such as a courtyard tree or a door. Begin before the point of interest. Match the camera height and vanishing point across the threshold. Leave enough quiet space for copy. A bright central subject often needs a left-side reading zone on desktop and a separate lower zone on portrait phones. Inspect the narrowest target manually.

| Visitor task | Possible path | What changes at the marker |
| --- | --- | --- |
| Choose a hotel room | Arrival → terrace → suite → availability | Jump to an accessible alternative, inspect the room and open the supplied calendar |
| Explore an exhibition | Entrance → work → materials → studio | Save works and export an itinerary for a later visit |
| Visit a shop | Facade → aisle → shelf → service desk | Inspect a detail and follow an approved catalog link |
| Compare properties | Street → living room → balcony → viewing | Pan at each stop and share a deep link to one viewpoint |

The template provides one shared outbound action. For separate inventory or per-room transactions, implement a validated route-to-product mapping in the host application, handle unavailable inventory and test the real destination without submitting orders.

## JSON contract

Use plain UTF-8 strings. Unknown keys, duplicate keys, invalid targets, unordered stops and path traversal are rejected. Check the [example](../examples/case.json) for a complete skeleton.

| Field | Meaning |
| --- | --- |
| brand, label, action | Short wordmark, chapter category and saved-list button. The same action label appears on a configured outbound link |
| accent | Six-digit hex color including #. Check visible contrast on every shot |
| sample | Boolean. Keep true until facts and assets are verified |
| url | Optional direct HTTPS destination in the saved list. The release check requires it |
| mode | arcade, orbit, reef, panorama or film |
| stops | Two to eight objects with unique lowercase slugs in id. Each at value is a normalized scroll position. Anchor the first at 0 and last at 1. Separate neighbors by at least 0.04 |
| title, copy, spot, detail | Each stop has a headline, overview, hotspot label and expanded text. Aim for 2–4 words in a title and 1–2 sentences in copy |
| paths | Optional list of up to four other stop IDs shown inside a marker. Keep the main path reversible |

Use `--release` as a content guard after checking the real link, claims, permissions and layout. It checks syntax and the sample flag only. It does not publish a site.

## Film and panorama

For film, put an authorized 0.5–60 second MP4, MOV, MKV or WebM under the project folder and set video to its relative path. Use one continuous take without hard cuts. Retain the original and inspect orientation, motion blur and duplicated frames first. The export samples 8–360 frames (count, default 96) at 768 and 1440 maximum edge, without audio. Choose count from the actual subject speed. Test the transfer size and seek latency before increasing it. Set focus between 0 and 1 for the horizontal crop anchor.

The curve is a list of [scroll position, source fraction] pairs. Both axes are normalized. Repeating a source fraction creates an exact hold. Example for a counter revealed at 42% of the clip and held through the middle of the page

```json
[[0,0],[0.33,0.42],[0.57,0.42],[1,1]]
```

The player bounds concurrent loads to three and retains at most seven film image references on narrow screens or eleven on wide ones. Browser caches and in-flight decodes add memory. Reduced motion and data saver select chapter frames only. A high-motion take may require more temporal samples or a custom streaming backend. Replacing the original with a tiny poster invalidates a motion review.

For panorama, add image and optional yaw in degrees from −180 to 180 on each stop. Give the builder level full-sphere 2:1 equirectangular JPEG, PNG or WebP images. It exports up to 4096 × 2048. Check the wrap seam and start angle. The renderer provides horizontal yaw and a fixed viewing pitch. Avoid inferring depth or floor dimensions from these images.

## Integration

Serve the export as a standalone route. Preserve its relative media names. In framework applications, scope styles, put event handlers in mount and cleanup hooks, remove document-global layout assumptions and cancel outstanding frame work when leaving the route. Keep stop IDs stable for shared links. The current runtime owns the URL fragment. Use the router's equivalent if another component already owns it. Change the HTML language and UI strings together when localizing.
