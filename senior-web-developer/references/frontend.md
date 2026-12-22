# Frontend and design

## Plan the first screen

Write the visitor's primary question and the next action. Sketch the reading order before styling. Choose a visual direction grounded in the product, its real content and available assets. Retain the brand's existing conventions when working in production.

| Surface | Give priority to | Check on a small screen |
| --- | --- | --- |
| Product or editorial page | Specific headline, real product imagery, one clear decision and credible supporting detail | The value and action stay understandable even if the image loads late |
| Search or catalog | Query, active filters, result count and useful comparisons | Filters open and close with focus restored. Back navigation preserves the query and position |
| Workspace or dashboard | The current task, exceptions needing action and the most useful comparison | Tables retain labels and offer contained scrolling or a purposeful compact view |
| Checkout or onboarding | Progress, total cost or commitment, editable inputs and confirmation | Keyboard and sticky controls do not cover the focused field or error |

Use typography, space and alignment to group related content. Reserve strong color for important actions and state. Repeated cards work best for comparable items. Use a consistent image treatment, sensible crops and meaningful alt text. Do not substitute decorative gradients or generic metrics for missing product content.

## Build the layout

- Use semantic landmarks, a clear heading hierarchy, anchors for navigation and buttons for actions. Keep DOM order consistent with reading and tab order.
- Begin with a narrow viewport. Let content determine breakpoints. Establish a maximum reading width, fluid gutters and a small spacing and type scale. Use CSS Grid for shared tracks and Flexbox for one-dimensional alignment.
- In a flexible row, give the shrinking child `min-inline-size: 0`. For long user content, use `overflow-wrap: anywhere` where appropriate. Find the element causing page overflow before clipping anything.
- Reserve media space using intrinsic dimensions or `aspect-ratio`. Supply responsive image sources, defer below-fold media and avoid lazy loading the primary visible image. Use fonts with appropriate licensing, fallbacks and only the weights used.
- Test light and dark surfaces if the product supports them. Keep focus indicators visible and avoid relying on color alone. Honor `prefers-reduced-motion`. Transitions should clarify continuity and must not block input.

## Define state ownership

Put shareable searches, page numbers and filters in the URL. Keep transient UI state near the control. Let the server own permissions, prices and durable records. Derive totals and filtered lists from one canonical source. For overlapping requests cancel the old request or ignore results whose request ID no longer matches.

| State | Expected behavior |
| --- | --- |
| Loading | Reserve space, label progress and prevent duplicate submissions |
| Empty | Distinguish a new workspace from a search with no matches. Offer the correct next action |
| Invalid | Keep entered values, connect messages to fields and move focus to the first issue or error summary |
| Network failure | Preserve the draft. Show retry options based on whether the server may already have committed |
| Success | Display the saved result, refresh dependent views and announce status without stealing focus |
| Expired session | Offer sign-in and return to a safe destination without leaking sensitive input into a URL |

## Accessibility and discoverability

Aim for [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/). Check contrast, including 4.5:1 for normal text and 3:1 for large text. Provide persistent labels, accessible names and descriptive errors. Test Tab, Shift+Tab, Enter, Space and Escape where relevant. For modal dialogs, place focus inside, keep it there while open and restore focus on close. Follow [ARIA Authoring Practices](https://www.w3.org/WAI/ARIA/apg/patterns/) for custom widgets.

For public pages, use descriptive titles, crawlable links and meaningful HTML. Set canonical URLs for genuine duplicates. Ensure missing pages return 404 and permanent moves have correct redirects. Add structured data only for visible, accurate content. Keep private content behind authentication even if excluded from indexing.

## Visual review

Inspect a narrow phone, a tablet and desktop with real content. Test 200% zoom, a long translated title, a missing image, keyboard-only input and a slow response. Compare screenshots to the intended hierarchy. Fix cramped controls, illegible text, empty space that obscures the next action and accidental shifts. Repeat the user journey after visual changes.
