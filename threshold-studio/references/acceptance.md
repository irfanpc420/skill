# Acceptance and failure recovery

Run the review tool from the skill directory against a fresh build. It serves local files through Playwright request interception and rejects unexpected resources. It uses Chromium at 1280 × 760 with motion and 390 × 844 with reduced motion. It checks each stop, viewport bounds, navigation, keyboard reversal, markers, focus return, deep links, reload, persistence, list downloads and the text guide. Treat failures as blocking until explained.

## Manual checks

- Load at the entry and at a deep link. Scroll slowly both ways, then jump rapidly between distant stops. A delayed film frame must never paint over the latest requested stop. Inspect the actual final frame before signing off.
- On a real phone try vertical swipes, horizontal drag, pinch zoom, rotation and browser toolbar changes. Check the top bar, hotspot, title and footer at every position. Verify that on-screen keyboard or zoom does not block a required action.
- With reduced motion on, navigate by named stops. Ensure text remains useful without a camera move. With JavaScript disabled, read the complete guide in document order. Use a screen reader and keyboard to open and dismiss the index and saved list.
- Simulate disabled storage and lost media. Confirm that a visitor can still reach the guide and the supplied action. When storage is unavailable, saved items last only for the open page.
- Inspect the source network transfer, memory and frame timings on the intended deployment. Distinguish total export bytes from bytes actually requested. The review tool does not measure real network behavior.
- Check that the real destination matches the promise. Do not enter payment information or send a live booking during a test. Verify success from authoritative state in an approved test environment.

| Symptom | First diagnostic | Repair |
| --- | --- | --- |
| Rapid scroll leaves an old scene | Compare canvas data-frame with the active stop and current request | Invalidate stale loads and prioritize the selected frame |
| A close-up hides the subject | Inspect the portrait screenshot | Adjust focus or prepare a separate portrait grade |
| A panorama appears blank | Check media origin, 2:1 dimensions and the network result | Serve over HTTP from the same origin and re-export |
| A marker or heading covers the action | Compare control bounds in the failing viewport | Shorten copy, move the marker or switch to normal flow |
| A URL changes on refresh | Check fragment ownership and scroll restoration | Let one router restore the exact destination |
| Release guard rejects the project | Review sample and url against the brief | Keep it as a preview until the real destination is available |
