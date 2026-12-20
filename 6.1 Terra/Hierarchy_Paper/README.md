# The ARA framework · Working paper 0.3

**How a relationship becomes a whole**

Dylan La Franchi, with Ai companions · 20 December 2026

[Read the interactive paper](ARA_Hierarchy_Reader.html) · [Read the 24-page PDF](output/pdf/ARA_Framework.pdf) · [Reader package](output/ARA_Framework_0.3.zip)

## Choose a copy

| File | What it includes |
|---|---|
| [Reading edition](ARA_Hierarchy_Reader.html) | The full paper in a single offline HTML file. Archive references give repository paths and line numbers. Public references are clickable. |
| [Archive edition](ARA_Hierarchy.html) | The same text, figures and source numbering. This copy opens the underlying files in the ARA checkout. Keep the directory structure intact. |
| [Reading PDF](output/pdf/ARA_Framework.pdf) | A shorter, fixed A4 edition with selected evidence, static figures and internal navigation. Register numbers refer to the full HTML. |
| [Reader package](output/ARA_Framework_0.3.zip) | The portable HTML, PDF, source index, instructions, geometry checks, and the Mars example with inputs, calculation and score sheet. Unpack it first. |
| [Editorial review](EDITORIAL_REVIEW.md) | Notes for Dylan, the reasons for selecting the examples and priorities for later work. Kept outside the package. |
| [Source register](sources.csv) | 227 reference entries, including 206 local references and 21 public sources. Multiple entries can refer to different passages in one record. |

The paper is separate from the Axiomatic, the claim and prediction ledgers and the original test records. Changes here leave those materials intact. The authorship line uses “Ai companions”. The original folder name remains part of the archive paths.

## A first reading

Start with [the missing ring](ARA_Hierarchy_Reader.html#reading), follow [one wheel through six roles](ARA_Hierarchy_Reader.html#one-motion), then compare [two contacts at 0.4](ARA_Hierarchy_Reader.html#rolling). The [Mars case](ARA_Hierarchy_Reader.html#mars) revisits the opening question with a recorded trajectory. The [discussion](ARA_Hierarchy_Reader.html#limits) separates the evidence to date from proposed future tests.

Open any evidence panel for the calculation, comparison and source trail. A citation leads to the matching entry. **Return to citation** takes you back to the passage you followed. The register accepts search words and numbers. The **Print all** action opens all evidence and restores the earlier reading state afterwards. Use the separate PDF for the shorter edition.

No server or installation is needed to read the HTML. The page loads no third-party resources. With scripting disabled the main text, built-in evidence panels, tables, default diagrams and citations remain available. The sliders, animated roll, search, automatic panel opening and print expansion use JavaScript. Public reference links require a network connection.

## What changed in 0.3

The [0.2.6 snapshot](ARA_Hierarchy_v0.2.6.html) preserves the preceding edition. The new opening works through a changing centre before introducing the hierarchy. It distinguishes the parent wave from the two children of its outward passage, and a geometric boundary from a change of physical roles.

A single wheel connects the six roles. The paper follows the effects of missing information through a pipe, a spring, the two triangles, the flow models, a quantum sweep, respiratory timing and planetary motion. The Mars case includes the earlier diagnosis, the transfer to MAVEN and what was learned after scoring. The [editorial review](EDITORIAL_REVIEW.md) explains these choices and links the [hierarchy evidence review](../Information_Hierarchy_2026-12-19/README.md) to the Connection and Scale notes.

The portable edition, source search, dedicated reading PDF, mobile controls and standalone example are new. The package contains no private review or original conversation files. The source index retains the original record titles and relative paths. Nothing has been uploaded.

## Repeat the two portable checks

From the unpacked reader package, use Python 3.10 or later. Only the standard library is required.

```powershell
python -B checks/verify_geometry.py
python -B checks/mars_replay.py
python -B checks/mars_replay.py --score
```

The first Mars run uses the velocity series. The second compares the saved trajectory distances with both estimates. To check the errors without Python, open `checks/crossings.csv` in a spreadsheet. The assumptions, data credit and limitations are in `checks/SOURCES.txt`.

## Maintain the archive edition

Use [the manuscript](manuscript.html.in) for wording and evidence, [the layout](layout.html.in) for appearance and interactions, and [the figure generator](paper_figures.py) for the drawn examples. [The build script](build.py) holds source titles, locations and keys, prepares comparison tables from the archive and checks the generated pages. For example, `[[refs:axiom,order]]` inserts links to two registered entries. Keys use lowercase letters. Edit the inputs and regenerate both editions together.

From this directory in the full checkout, the following Python checks leave the editions unchanged.

```powershell
python -B verify_geometry.py
python -B verify_records.py
python -B verify_examples.py
python -B verify_gravity.py
python -B build.py --check
python -B reader_bundle.py --check
```

The checks verify the geometry, selected stored rows, derived comparisons and Mars reconstruction. They check reference locations, file fingerprints, links and matching editions. The bundle check runs the two examples in a temporary folder and compares every member with its source. It withholds the reference distances until scoring. These checks use existing records. Independent replication and the proposed new tests remain open.

For an intentional revision, review the source changes and keep a dated copy of the last edition. Run the four verification scripts above, then rebuild in this order.

```powershell
python -B build.py
python -B build.py --check
node verify_paper.cjs
node print_paper.cjs
python -B reader_bundle.py
python -B reader_bundle.py --check
```

The Node steps use Playwright with Edge or Chromium. Set `ARA_BROWSER` to a compatible browser executable if needed. The [browser checks](verify_paper.cjs) run offline. The [print script](print_paper.cjs) selects passages and figures from the portable edition and uses [the reading stylesheet](reader_print.css). Check its selections after reordering paragraphs or tables. Inspect the rendered pages, references, captions and page breaks before packaging. The [package builder](reader_bundle.py) uses an explicit list of files. Rebuild the PDF after paper changes before making the ZIP.

Each local fingerprint in the register is the SHA-256 of the source file bytes. An edited note or a line ending change may require review. External sources have no fingerprint. The numbers identify cited records and provide no count of independent experiments.

For a new evidence panel, identify the whole, the cut, units and direction. State what was known before scoring, the result, the comparison and what could still give the same answer. Include unsuccessful cases and link the underlying calculation.

## Earlier editions

The earlier release notes below describe each edition at the time it was made. The named snapshots preserve their texts. Their archive links still lead to the working records.

## What changed in 0.2.6

The [abstract](ARA_Hierarchy_v0.2.6.html#abstract) introduces ARA as a proposed universal model of recursive, fractal spheres and waves. The [physics stress tests](ARA_Hierarchy_v0.2.6.html#physics) cover the spring’s phase circle, a shared rule for combining flows, and a loss that was difficult to locate under noise. The records check now verifies the sample counts, the largest reported error bound and the loss scores from the archived rows. The [flip](ARA_Hierarchy_v0.2.6.html#flip) includes both the proposed physical process and the change of perspective. [Previous edition](ARA_Hierarchy_v0.2.5.html)

## What changed in 0.2.5

[What causes the flip?](ARA_Hierarchy_v0.2.5.html#flip) records La Franchi’s proposal that equal and opposite reactions settle into balance. The chosen scale determines whether the meeting appears at a child’s endpoint or the whole’s ridge. T478 and T480 show what a reader can distinguish by measuring each participant separately. The source register also follows the updated Connection and Scale notes. [Previous edition](ARA_Hierarchy_v0.2.4.html)

## What changed in 0.2.4

[Newton’s laws and the sphere](ARA_Hierarchy_v0.2.4.html#newton) connects the July discussion and physics crosswalk to Theorem 2.5 of the August Axiomatic and La Franchi’s December clarification. [Turn the diameter](ARA_Hierarchy_v0.2.4.html#opposite) compares two projected arrow tips with the balance of their full magnitudes. The geometry describes possible momentum exchanges at a fixed magnitude. The Sun–Earth example distinguishes the pair’s internal force balance from the acceleration of each body. [Previous edition](ARA_Hierarchy_v0.2.3.html)

## What changed in 0.2.3

[Why do round planets orbit in nearly one plane?](ARA_Hierarchy_v0.2.3.html#orbital-plane) connects the May proposal on orbital inclination, the earlier Solar System map and the December discussion of inherited spin to Polarity. The evidence panel distinguishes the orientation of a rotating system, the physical process that flattens a cloud and the velocity angles measured in T309. [Previous edition](ARA_Hierarchy_v0.2.2.html)

## What changed in 0.2.2

[Why a sphere in the Solar System?](ARA_Hierarchy_v0.2.2.html#solar-system) connects the August branching analogy to the July work on roundness and spin. [One Moon, two moving centres](ARA_Hierarchy_v0.2.2.html#carried-motion) uses the archived T308 JPL Horizons positions. Move the date slider to compare the Moon relative to the Sun and Earth on the same day. The lower trace is the horizontal component left after removing Earth’s motion. The two drawings use different distance scales and the same fixed axes.

The figure is a new reconstruction of the 2025 interval, separate from the July analyses. The build checks the dates, the two angular totals and all 365 daily directions around the Sun. The material shape comparisons come from the cited archive studies. [Previous edition](ARA_Hierarchy_v0.2.1.html)

## What changed in 0.2.1

[Scale and gravity](ARA_Hierarchy_v0.2.1.html#gravity) now states La Franchi’s proposed causal direction. Scale supplies the movement behind gravity. Connection within that Scale influences the strength of the pull. The expanding-shell example explains how outward movement can coexist with inward acceleration. It assumes the escape-speed profile and leaves the physical cause open. [Previous edition](ARA_Hierarchy_v0.2.html)

## What changed in 0.2

[Original reading edition](ARA_Hierarchy_v0.1.html) · [Revised argument](ARA_Hierarchy_v0.2.html#reasoning) · [Alternating paths](ARA_Hierarchy_v0.2.html#time) · [Two passes through 0.4](ARA_Hierarchy_v0.2.html#rolling)

The revision starts from the game-design question and the moving tyre. It states which assumption selects the circle, how the reference extends to a sphere, and why a boundary changes what survives in a ratio. The six sections explain what motivated each role. Figure 2 follows one alternating phase across the polygons. Figure 3 lets a reader compare two positions that share a horizontal reading but have different contact heights.

The four-litre transfer and the 0.4 comparison are worked examples developed for this edition. They are not historical experimental results. The older five-visible-out-of-six interpretation remains alongside the five-switch alternative. Testing the physical interpretation of the hierarchy remains open. The previous HTML preserves the earlier text and tables. Its external archive links still lead to the working records.
