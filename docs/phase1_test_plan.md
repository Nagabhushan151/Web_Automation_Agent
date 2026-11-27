# Phase 1 Test Plan

- Unit: locator candidate generation and Pydantic schema validation.
- Integration: launch Chromium against repeatable local HTML fixtures.
- Verify native inputs, buttons, links, selects, textareas, checkboxes/radio controls and ARIA/custom controls.
- Verify accessible names, labels, states, bounding boxes, hidden elements and duplicate IDs.
- Verify locator match counts, original-element identity, ambiguity and reliable-locator counts.
- Verify password values and form values are redacted.
- Verify dynamic element discovery and stabilization warnings.
- Verify screenshot and JSON serialization.
- Error cases: navigation timeout, document replacement, inaccessible URLs and missing attributes.
