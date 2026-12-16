# Browser review — 10 September 2026

The generated offline HTML was inspected through a temporary loopback-only preview of this directory. The delivered file remains standalone; the preview server is not a dependency.

Verified in the Codex in-app browser:

- Initial route renders the five intended addresses and populates the selected identity's description.
- Switching to the geometry page renders both published examples.
- Changing the PN23 pair from `1 ↔ 13` to `3 ↔ 11` changes the children from `(1,1)` to `(0,2)` while retaining parent mean `1`.
- The source control opens the PN23 excerpt with matching line numbers and the recorded file hash; closing it restores the page.
- The text connection control opens the relevant edge explanation and both endpoint controls.
- Whole-chart selection renders all 18 addresses and 23 relationships.
- The fitted overview was revised to retain readable identity labels and reveal subtitles on zoom; the final page was reloaded and visually checked.

The browser automation accessibility API did not support direct programmatic activation of an SVG group. The equivalent native text controls worked. SVG pointer/keyboard handlers are present, but their direct activation was not separately verified here. Responsive CSS is included; this pass inspected the desktop viewport, not an exhaustive device matrix.

Source destinations were verified on disk by the builder. Complete-source links are repository-relative for the delivered file; the temporary preview served only this atlas directory, so source-file navigation outside that directory was not exercised there.

These are interface and provenance-integrity checks, not a scientific reanalysis or replication of the cited reports.

## Version 0.2 — rotatable 3D hierarchy

Verified the default five-node route, native label selection and populated inspector, camera button rotation, actual pointer-drag orbit, 2D/3D switching, and the complete 18-node view. A regression in SVG hidden-state switching was fixed and the original 2D chart then rendered correctly.

The expanded whole-chart view was inspected after resize settled. Label placement was improved to avoid label overlap in that view. Expand and its visible Return to chart control both worked; Front reset the camera to zero rotation and tilt. All declared local parent/child world heights and equal-height alternative views passed builder checks. Vertical spacing remains illustrative, not measured octave spacing.

Shift-pan, wheel zoom, every possible orbit angle and a full mobile-device matrix were not separately verified. This review covers the desktop interactions above. The temporary loopback preview is not required by the delivered standalone file.
