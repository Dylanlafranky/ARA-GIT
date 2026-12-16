# Identity star charts

First edition: [Prime identity star chart](prime_star_chart.html), assembled 10 September 2026.

**Version 0.2:** rotatable 3D hierarchy added at Dylan's request. The original 2D chart remains available from the view switch.

This is a local, offline relational reading map requested by Dylan, using selected prime lineages through PN42. It preserves different cuts of related objects, directions through their children and neighbours, and corrections recorded during the investigation. It is an AI-curated draft awaiting Dylan's review of the chart assignments. It does not change canonical ARA definitions or any test verdict.

## Explore

- **Explore relations:** choose a route, then select an identity or connection. The panel identifies the object, cut, local orientation, mathematical operator, origin, recorded evidence and unresolved boundary. Pan and zoom or use the text selector.
- **3D hierarchy:** drag to orbit, Shift-drag to pan, and scroll or use +/− to zoom. Front, Above, Reset view and Expand provide alternate views. Labelled spheres are native selectable buttons. World Y points upward: the eight declared local parent/child orderings keep each child below its parent. Alternative views share a height. Camera rotation never changes those world coordinates.
- **Open the geometry:** inspect PN23's three different child pairs beneath the same parent mean, and the selected four-child alignment at 510 in two distinct coordinates.
- **How the map changed:** follow selected investigation turns, including Dylan's corrections and the PN36 proxy/intent distinction.
- **Source records:** read line-numbered excerpts and open complete repository documents.

Screen positions, circle sizes and line lengths are schematic. They are not measured rungs, physical coordinates or estimates of coupling strength. A visual connection has its own typed, sourced explanation; it does not automatically mean physical causation. Unshown relationships are not claimed absent. A/B assignments are local to the selected operator. Number order, prime occurrence order, sieve-gate order, wheel lift and physical time must remain distinguishable.

The 3D layout is a partial hierarchy, not one universal tree. A pooled gap population sits above individual gap readings; a wheel sits above its residue pairs; lower and upper factor bands sit inside the complete field. Separate representations of one parent share height. Nodes without an established parent/child rung (such as the projected-ruler proposal) explicitly describe their display placement in the inspector. Vertical distances are arbitrary display units, not octave measurements. The generic child-gate node denotes a role across these views, not a claim that one specific q belongs to both complementary bands of a fixed parent.

## Provenance and limits

The source registry links reports, corrections, selected session summaries and earlier mappings. Session summaries are not verbatim transcripts; the atlas does not independently authenticate historical timing, ignorance or blindness. Frozen/held-out status and reported scores are attributed to the relevant source reports. No large prediction CSV, raw target archive or protected anchor was opened, and no scientific test was rerun to build this map.

The historical prime route ends at PN42's unresolved phase/rate/dominant-child operation. Its later note about MX10 does not close that algorithmic gap. Dylan subsequently directed the restart toward path/history Irrationality Di-ARA: see the separate [T477 report](../../analysis/prime_irrationality_history/report.html). This preserves the old route without requiring its Phi-era handover to lead the new test. Quantum is a candidate next atlas, not included or implicitly assigned to these prime roles.

The older mapping atlas remains historical provenance. Its Phi display ruler and former broad phase assignments are not inherited as measurements in this chart.

## Files and rebuild

- `prime_chart_content.py`: curated source registry, identity/cut records, relationships, routes and history.
- `prime_star_chart.template.html`: offline interface; no external libraries or network requests.
- `prime_scene3d.js`: depth-sorted orthographic 3D renderer with fixed world coordinates, camera rotation, hit testing and selectable labels; embedded into the generated standalone HTML.
- `build_atlas.py`: checks references and small published examples, hashes the source files, and generates the artifacts.
- `prime_star_chart.json`: reusable structured chart data, including excerpt snapshots.
- `source_manifest.json`: repository-relative paths, source kinds, anchor lines and SHA-256 fingerprints.
- `validation.json`: artifact integrity checks, not validation of ARA or a scientific replication.

From this directory, run `python build_atlas.py`. Python's standard library is sufficient. The generated HTML includes the data and works directly from a local file URL.

## Adding another domain or route

Each address needs a persistent ID, identity, boundary/grain, local orientation, observable/operator, plain interpretation, provenance of the assignment, evidence and limits. Each relationship needs endpoints, its exact meaning, evidence type and sources. Keep research chronology separate from object relationships.

Do not fill unknown coupling strengths, scale conversions, poles or phases with plausible-looking values. Record them as unassigned. Preserve a changed interpretation beside the result it qualifies. A new test or mathematical claim still follows the repository's translation-fidelity protocol; this map is a navigational aid, not a substitute for that gate.
