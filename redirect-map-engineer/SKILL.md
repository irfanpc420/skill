---
name: redirect-map-engineer
description: "Review exported same-site URL migrations for redirect loops, missing landing pages and avoidable hops before deploying a site redesign."
---

# Redirect Map Engineer

Use paths exported from the previous sitemap, access logs and the new router. Keep case and trailing slashes intact. Resolve each path to its final published target. Block loops and missing destinations.

Flatten intermediate redirects where semantics allow. Check old links, query forwarding, canonical tags and actual HTTP status separately on a staging host.

From the installed folder run `python3 scripts/tool.py examples/case.json` to learn the format. Substitute a sanitized local case and compare the relevant output fields. [Input contract and limits](README.md).
