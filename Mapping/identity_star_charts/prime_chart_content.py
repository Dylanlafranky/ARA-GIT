"""Curated prime atlas. Source statements, not a new prime experiment.

Edit this small registry and run build_atlas.py. Positions are drawing coordinates.
"""

META = {
    "title": "Prime identity star chart",
    "version": "0.2",
    "assembled": "2026-09-10",
    "scope": "Selected prime lineages through PN42, with July session summaries and later scope corrections.",
    "review": "AI-assembled reading map; Dylan has not yet reviewed these chart assignments.",
    "geometry": "Schematic layout. Screen position, circle size and line length do not measure rung, coupling strength or physical geometry.",
}

SOURCES = {}
def source(key, path, title, kind, anchor):
    SOURCES[key] = dict(path=path, title=title, kind=kind, anchor=anchor)

P = "analysis/primes/"
F = "FableConvo/"
source("capstone", P+"PRIME_THREAD_CAPSTONE_AND_CLOSURE_2026-07-21.md", "Prime thread capstone and later addenda", "Synthesis", "## What is worth carrying")
source("pn1g", P+"PN1G_PRIME29_TRANSFER_REPORT.md", "PN1G · frozen prime-29 wheel transfer", "Test report", "## Answer first")
source("pn9", P+"PN9_TANGENT_SPHERE_RIDGE_SCALE_REPORT.md", "PN9 · tangent gap-spheres", "Test report", "## 1. What was tested")
source("pn17", P+"PN17_ONE_SHOT_LOCAL_RIDGE_REPORT.md", "PN17 · full local child field", "Test report", "## Frozen construction")
source("pn23", P+"PN23_ANTI_PAIR_FRACTAL_LIFT_REPORT.md", "PN23 · recursive anti-pair reconstruction", "Test report", "## Frozen test")
source("pn26", P+"PN26_DOMINANT_PARENT_RIDGE_LOCATOR_REPORT.md", "PN26 · complete lower-parent locator", "Test report", "## Frozen construction")
source("pn34", P+"PN34_FILL_RANK_BUDGET_REPORT_2026-07-22.md", "PN34 · omitted-parent rank budget", "Test report", "##")
source("pn37", P+"PN37_FULL_CHILD_ARA_PHI_REPORT_2026-07-23.md", "PN37 · complete factor-child field", "Test report", "##")
source("pn38", P+"PN38_CHILD_FILL_RESOLUTION_REPORT_2026-07-23.md", "PN38 · resolution sensitivity", "Post-hoc analysis", "## Result")
source("pn39", P+"PN39_INDIVIDUAL_PRIME_CHILD_RASTER_NOTE_2026-07-23.md", "PN39 · individual-prime child raster", "Opened-data visualization", "## Purpose")
source("pn40", P+"PN40_DIAGONAL_CHILD_BAND_REPORT_2026-07-23.md", "PN40 · child-band continuation", "Development / same-file transfer", "## Arithmetic source")
source("pn41", P+"PN41_PRIME_THALWEG_PHI_REPORT_2026-07-23.md", "PN41 · factor-gated thalweg", "Test report", "##")
source("pn42", P+"PN42_PRIME_AS_TEARA_SINGULARITY_NOTE_2026-07-23.md", "PN42 · prime as TE-ARA completion", "Untested conceptual note", "## Dylan's correction")
source("centering", P+"PN_CENTERING_TERMINOLOGY_CORRECTION_2026-07-19.md", "Centering and terminology correction", "Interpretation correction", "## Correction 4")
source("scope36", P+"PN36_GEOMETRY_SCOPE_AMENDMENT_2026-07-22.md", "PN36 · tested proxy versus intended projection", "Scope correction", "## Correction")
source("glossary", P+"PRIME_TEST_RELATIONAL_GLOSSARY.md", "Prime relational glossary", "Reference", "## The ten-second map")
source("s510", F+"NOTE_PRIME_510_RESONANCE_RIDGE_2026-07-21.md", "510 · Dylan's four-child resonance observation", "Interpretive arithmetic note", "## Exact arithmetic")
source("sgaps", F+"SESSION_RECORD_2026-07-23_ALL_MEASURED_PRIME_ARA.md", "Session · all measured adjacent primes", "Session summary, not verbatim transcript", "## Request and interpretation")
source("schild", F+"SESSION_RECORD_2026-07-23_PRIME_FULL_CHILD_ARA_AND_PHI.md", "Session · Dylan's parent/child correction", "Session summary, not verbatim transcript", "## Dylan's correction")
source("sthalweg", F+"SESSION_RECORD_2026-07-23_PRIME_THALWEG_AND_PHI.md", "Session · river, handover and terminal correction", "Session summary, not verbatim transcript", "## Dylan's geometric proposal")
source("sscope", F+"SESSION_RECORD_2026-07-22_PRIME_GEOMETRY_AND_AUDIT.md", "Session · geometric corrections and audit", "Session summary, not verbatim transcript", "## 3. The PN35/PN36 geometry correction")
source("oldmap", F+"ARA_MAPPING_PRIMES.md", "Earlier prime / zeta mapping", "Historical mapping", "#")
source("oldatlas", "Mapping/README.md", "Older cross-domain mapping atlas", "Historical mapping", "# Mapping")
source("fidelity", F+"ARA_TRANSLATION_FIDELITY_PROTOCOL.md", "Translation fidelity protocol", "Methodology", "## Purpose")

NODES = []
def node(id, label, subtitle, group, xy, status, identity, cut, orientation, operator, meaning, origin, evidence, limit, refs):
    NODES.append(dict(id=id, label=label, subtitle=subtitle, group=group, x=xy[0], y=xy[1], status=status,
        identity=identity, cut=cut, orientation=orientation, operator=operator, meaning=meaning,
        origin=origin, evidence=evidence, limit=limit, refs=refs))

node("integer", "Chosen integer", "N · the current address", "children", (530,350), "exact",
     "One specified integer N, or a specified candidate N+t.", "Number-line position, with a declared local interval and gate boundary.",
     "Moving along N and moving up the list of gates q are different operations. Neither is automatically physical time.",
     "N → {N mod q : q in the declared lower-gate set}",
     "Keep the number's identity fixed while opening its child relations. Then distinguish a new number from a new view of that number.",
     "PN17 operationalized the request to stand at an arbitrary number, inspect its children and correct locally.",
     "PN17 sealed N=400,000,000,000 → N+19 before independent primality validation.",
     "This address alone is not a complete ARA phase and does not tell us the next prime.", ["pn17", "pn42"])
node("gate", "One child gate", "q · retain its identity", "children", (315,175), "exact",
     "One lower prime q acting as a divisibility gate relative to N.", "One modular child, not an average over primes or gates.",
     "A_q: phase since a collision. B_q: complementary phase. These are local labels.",
     "A_q(N)=2(N mod q)/q; B_q(N)=2−A_q(N)",
     "Track the same gate while the number changes. Its phase runs around its own 0–2 coordinate.",
     "PN17 retained complete child phases; Dylan's later correction requested this native child grain in PN37.",
     "The coordinate is exact modular arithmetic. PN37 evaluated 286,253,917 child relations.",
     "An A/B sum of 2 is built into this coordinate; it does not independently establish the whole TE-ARA ledger.", ["pn17", "schild", "pn37"])
node("field", "Complete child web", "all required q · collisions", "children", (365,515), "exact",
     "The complete lower-prime gate inventory for a declared candidate interval.", "For PN17, all prime q through the square root of the block's upper endpoint.",
     "Gate order resolves the candidate; number-line offset locates the first survivor.",
     "C_N(t)=Σ_q 1[(N+t) mod q=0]", "The parent field retains every child's strike schedule. Quiet means no retained factor hits that candidate.",
     "The full web succeeded where scalar parent averages did not retain location.",
     "PN17 used 51,526 gates and recovered the first quiet offset +19 exactly; report validation 26/26.",
     "A candidate is certified prime only when the required factor coverage is complete (with the usual small-number sieve handling). This is a segmented-sieve crosswalk.", ["pn17", "capstone"])
node("childmean", "Compressed parent", "mean of the child phases", "children", (85,370), "observed",
     "One prime parent's mean child coordinate, or the explicitly labelled pooled population mean.", "An aggregation of the factor-child vector; these two averaging levels must remain distinct.",
     "Below/above 1 retain modular orientation; averaging discards individual child identities.",
     "For each prime p: mean_q A_q(p)", "A near-1 reading can coexist with broad child asymmetry. Open the vector to see what the average hides.",
     "Dylan compared the earlier aggregate reading to the LLM ridge problem and asked to measure the children.",
     "PN37: per-parent median 1.00027217; mean individual child distance from 1 ≈0.499797. Only q=2 gives exact ridge children for these odd primes.",
     "The mean cannot reconstruct the lost child vector. PN38 also showed that bin occupancy means move mechanically as 2/B.", ["schild", "pn37", "pn38"])
node("transport", "Follow the child", "circular phase transport", "children", (80,105), "mixed",
     "The same gate q across successive known prime parents p_i.", "PN39's individual-parent raster, then PN40's band continuation.",
     "Horizontal axis: prime occurrence order. Vertical axis: modular ARA, wrapped at 2→0.",
     "A_q(p_next) = [A_q(p)+2(p_next−p)/q] mod 2", "The child follows a traceable circular route; different prime gaps change how quickly it moves on the displayed chart.",
     "PN40 records Dylan identifying rising crests and mentally wrapping the diameter into a circle before fitting.",
     "A frozen three-band fit continued into the second half of the same file. The exact transport equation explains a source of the moving bands.",
     "The observed screen angle depends on the axes. Same-file continuation is not a new blind interval or an unseen-prime forecast.", ["pn39", "pn40"])
node("factor", "Factor and reflection", "d ↔ N/d", "children", (545,65), "exact",
     "A divisor d and its partner N/d within one factored integer N>1.", "Logarithmic factor diameter, separate from modular phase.",
     "Reflection around 1 exchanges d and N/d; the square root is the midpoint.",
     "x_N(d)=2 log(d)/log(N); x_N(d)+x_N(N/d)=2", "Two multiplicative partners close a diameter; a self-reflected divisor at sqrt(N) sits at 1.",
     "The 510 note makes explicit that a factor-position ridge differs from simultaneous phase alignment.",
     "For 510, none of its prime factors sits at x=1; each has an exact reflected partner.",
     "A factor-space coordinate is not the same observable as A_q(N). Known factors are inputs here.", ["s510"])
node("coherence", "Collective alignment", "510 · four voices together", "children", (780,80), "exact",
     "The selected gate set {2,3,5,17} at integer 510.", "Simultaneous modular phase closure of that declared set.",
     "Each gate has its own period; joint repetition occurs at multiples of the least common multiple.",
     "lcm(2,3,5,17)=510; θ_q(510)=0", "A parent can show one coordinated event while its children occupy different factor positions.",
     "The note attributes the four-collision observation and resonance-ridge interpretation to Dylan.",
     "Exact synchronization for this set. Its four prime-factor log positions also sum to 2.",
     "This is a selected child set, not every lower gate at 510. Phase coherence 1 and factor closure 2 are different readings; no physical-energy resonance is established.", ["s510"])
node("gap", "Neighbouring primes", "incoming ↔ outgoing gap", "lateral", (825,350), "exact",
     "A known prime p and its two known neighbouring primes.", "Lateral spacing around p; the neighbour identities are retained.",
     "x below 1: outgoing gap smaller; above 1: outgoing gap larger. Swapping gaps gives 2−x.",
     "x=2g_out/(g_in+g_out)", "Read the asymmetry between the two adjoining intervals without replacing it by a population average.",
     "The 23 July session distinguishes this spacing cut from the internal multiplicative children.",
     "44,360,409 internal prime nodes were decompressed across five previously opened PN7B windows.",
     "The next neighbour is already known in this measurement. This ratio alone is not a next-prime prediction.", ["sgaps", "pn9"])
node("contact", "Two gap-spheres", "the prime is their contact", "lateral", (1090,255), "mixed",
     "The incoming and outgoing gap intervals represented as diameters of tangent circles/sphere sections.", "PN9's contact balance plus local scale L.",
     "x carries relative gap shape. L carries the absolute mean gap size; retain both for reconstruction.",
     "L=(g_in+g_out)/2; g_out=xL; g_in=(2−x)L", "The contact locates the prime between two neighbouring identities. Unequal sizes shift the balance while preserving contact.",
     "PN9 explicitly identifies this as the contact construction Dylan described.",
     "Exact reversible geometry. PN9's primary 24-bin cross-scale transfer failed; a coarser sensitivity gave a different outcome.",
     "Tangency works for any strictly increasing sequence. Geometry alone does not distinguish primes, and the fine-grain bridge was not rung-invariant.", ["pn9"])
node("gapmean", "Population ridge", "many asymmetric neighbours", "lateral", (1090,490), "observed",
     "The population of internal prime nodes across five opened windows.", "Average of lateral gap ratios, not a reading of one prime or its factor children.",
     "Reversed gap pairs nearly balance over this population.",
     "mean_p x(p)=0.9999986966", "At this resolution the whole reads near 1 even though most individual nodes remain asymmetric.",
     "Dylan asked for ARA between all primes; the session records how 'all' was bounded to the measured windows.",
     "Only 2.1178% of measured nodes have equal incoming/outgoing gaps; about 97.88% do not.",
     "This is a different parent average from the factor-child centroid. Near equality is not proof of a universal quiet state.", ["sgaps", "schild"])
node("wheel", "Whole wheel", "M · repeating survivor pattern", "wheel", (65,745), "exact",
     "A complete residue pattern for a declared set of prime gates, repeating modulo M.", "All allowed residue lanes and their circular gaps in one period.",
     "Around a wheel: lateral position. Adding a new gate: a lift to a new wheel. Decimal windows are another scale again.",
     "allowed(r) ⇔ gcd(r,M)=1", "The repeating connection pattern becomes an identity in its own right and can be decompressed into lanes.",
     "The glossary prevents confusing a particular gate, a full wheel, a sampled integer window and a test number.",
     "PN1G's neutral ordered relation structure transferred to the frozen prime-29 wheel on all six registered checks.",
     "Wheel survivors are candidates; larger factors may remain. PN1G did not assign universal Space/Time or A/B meanings.", ["glossary", "pn1g"])
node("pair", "Opposite lanes", "r ↔ M−r", "wheel", (290,855), "exact",
     "A reversible pair of surviving residue lanes within one wheel M.", "Two orientations of the declared modular pair.",
     "One stored representative recovers the opposite through reflection.",
     "B=M−A", "Preserve the relation so the opposite can be reconstructed, rather than discard an independent child.",
     "PN23 turned the recursive anti-pair proposal into a frozen lift rule.",
     "Exact lossless 2:1 lane storage across the tested lifts, including the held-out gate 17.",
     "The count of independent pairs still grows. This does not compress the whole wheel into two scalar identities.", ["pn23"])
node("lift", "Next wheel", "M → M·q", "wheel", (515,770), "exact",
     "Parent wheel lanes replicated and filtered by one new coprime prime gate q.", "Child-copy index k at this one lift; q is not a physical frequency assignment.",
     "The opposite killed copy is k_B=q−1−k_A.",
     "k_A≡−rM⁻¹ (mod q); x_A=2k_A/(q−1); x_B=2−x_A", "The same local rule survives the next wheel. Asymmetric child positions can still give a pair mean of 1.",
     "The smallest PN23 rung explicitly distinguishes (1,1), (0,2) and (2,0) beneath the same adult mean.",
     "Held-out 30030×17: 92,160 residues recovered with no missing or extra values; 40/40 report validation.",
     "These killed-copy positions use denominator q−1. Do not substitute the raw child phase denominator q.", ["pn23"])
node("locator", "Lower parent A", "retain its full child wave", "prediction", (670,575), "mixed",
     "PN26's complete lower band of prime gates for one scale cohort.", "Split the full gate inventory at its nearest cumulative-log half; retain A's complete survivor pattern.",
     "A and B name lower/upper factor bands for this experiment, not universal Connection/Time.",
     "Δ₁(N)=min{t>0 : no q in A divides N+t}", "Use the full immediate lower parent, then follow its quiet states. The parent includes many children.",
     "The report records the correction from two isolated large factors to the whole child wave underneath the target scale.",
     "Fresh 6,000 anchors: 5,639 first states and 5,998 first-three lists included the next prime. The frozen 50-point wheel advantage failed.",
     "Partial-sieve ranked support, not a cheap exact prime generator. The constant 3.5 route names a frame, not the changing offset.", ["pn26", "capstone"])
node("upper", "Complementary parent B", "what A leaves unresolved", "prediction", (1090,735), "mixed",
     "The remaining upper band of required factor gates in the PN26 split.", "Its inverse survivor-density contribution, grouped by scale cohort in PN34.",
     "Complement to the local lower parent A, not a measured physical Time wave.",
     "R_B=∏_(q in B) q/(q−1); π_k=1−(1−1/R_B)^k", "The omitted parent helps estimate how deep the shortlist should be.",
     "PN34 extends the seed/fill coordinate to the part of the parent that PN26 omitted.",
     "The reports record 9/9 calibration and 6/6 budget gates passed; the exact scale-order endpoint failed.",
     "A cohort-level prior cannot identify which individual candidate is the false first survivor.", ["pn34", "glossary", "capstone"])
node("handover", "Survivor handover", "a channel changes at a strike", "prediction", (870,865), "mixed",
     "A candidate path displaced when an added factor gate strikes the current candidate.", "PN41's local interval split inside a natural factor-gated thalweg.",
     "U is the old channel position within the new surviving interval [L,R].", "f=(U−L)/(R−L); m=min(f,1−f)",
     "The route can be followed through successive child constraints toward a surviving prime.",
     "Dylan's wave-pool / river proposal framed composite collisions as terrain and the quiet route as a thalweg.",
     "Both frozen targets rejected the tested Phi split; folded means ≈0.3300 and medians 1/3.",
     "The exact endpoint uses complete sieve arithmetic. Local split, whole-path curvature and terminal singularity are separate claims.", ["sthalweg", "pn41"])
node("completion", "Terminal / new source", "PN42 · the proposed next bridge", "prediction", (845,620), "open",
     "The proposed completed multiplicative parent viewed across its boundary, then the prime as a new factor source.", "Lateral contact and vertical completion are proposed directional readings of one event.",
     "Lateral ridge 1; vertical 2→0 completion; next role begins as a source. These assignments remain conceptual here.",
     "Proposed: p̂=N+(2−a(N))/v(N)", "The next prime would be located by remaining phase distance, if phase, rate and dominant-child selection can be defined independently.",
     "Dylan's final post-PN41 correction says a prime should not be flattened to just a ridge.",
     "PN42 preserves the intended geometry and the unresolved definitions. It records no successful forward test of this rule.",
     "a(N), v(N), and a label-free dominant-child rule are missing. Existing child closure does not supply them automatically.", ["pn42", "sthalweg"])
node("projection", "Two views, one traversal", "continuous projected rulers", "lateral", (1065,65), "open",
     "One common traversal u viewed head-on and through a pentagonal angle.", "Corrected PN36 intended projection; not the tested nearest-fivefold quantizer.",
     "Head-on S=2u, projected P=φu; the reversed view is 2−φu.", "P(u)=2u cos(36°)=φu", "Changing the view changes the ruler reading while retaining the underlying traversal.",
     "Dylan corrected the AI's nearest-vertex translation after PN36; the scope amendment keeps both records.",
     "The projection identity is exact. PN36's failed quantized locator did not test this corrected continuous object.",
     "No independently defined prime-location event follows from this projection alone.", ["scope36", "sscope"])

EDGES = []
def edge(a,b,label,kind,explanation,refs):
    EDGES.append(dict(id=f"{a}--{b}", a=a,b=b,label=label,kind=kind,explanation=explanation,refs=refs))
edge("integer","gate","open one child's relation","exact","At a fixed integer N, choose and retain a particular gate q; evaluate its modular phase.",["pn17"])
edge("gate","field","retain all required children","exact","The full collision field combines the schedules of every gate required by the interval boundary.",["pn17"])
edge("gate","transport","follow the same q","exact","Keep q fixed across changing parent primes. The next gap advances the modular phase by 2g/q.",["pn40"])
edge("field","childmean","compress; identities are lost","exact","A mean can summarize the vector but cannot invert it. The parent-centering operation is many-to-one.",["schild","pn38"])
edge("childmean","transport","decompress the moving field","observed","PN39 opened individual parents; PN40 followed the resulting bands. An almost fixed centroid does not imply static children.",["pn39","pn40"])
edge("integer","factor","change to factor space","exact","This changes the observable from modular phase to relative logarithmic factor position. It is not a unit conversion between identical coordinates.",["s510"])
edge("gate","coherence","align a declared child set","exact","At 510 the four selected prime periods all divide the integer and have phase zero.",["s510"])
edge("factor","coherence","same 510; different readings","exact","At 510, selected prime-factor positions sum to 2 while modular coherence is 1. No individual prime factor sits at the factor midpoint.",["s510"])
edge("integer","gap","open the lateral neighbours","exact","Requires a known prime and both neighbours. This adds information not present in the bare integer address.",["sgaps"])
edge("gap","contact","wrap intervals as diameters","exact","Using each adjacent gap as a diameter yields tangent circles at p. Keeping absolute scale preserves the two gaps.",["pn9"])
edge("gap","gapmean","average across identities","observed","The measured population nearly balances even though only 2.1178% of individual nodes have equal gaps.",["sgaps"])
edge("gapmean","childmean","compare grain effects","interpretation","These are analogous losses under aggregation in different cuts, not interchangeable parent values or a proved conversion.",["sgaps","schild"])
edge("wheel","pair","open reflected lanes","exact","Coprimality to M is preserved under r↔M−r, so the two lanes are related by an exact reflection.",["pn23"])
edge("pair","lift","reconstruct the opposite child","exact","The killed child-copy reflection is k_B=q−1−k_A. Reuse this law at each tested wheel lift.",["pn23"])
edge("lift","wheel","close the next wheel","exact","Surviving child pairs form the next whole wheel at modulus Mq. This is a recursive operation, not chronological ordering of reports.",["pn23"])
edge("gate","lift","add one new coprime gate","exact","The new prime gate filters lifted copies. A gate identity and a killed-copy index are different objects.",["pn23"])
edge("field","locator","retain the lower band","exact","PN26 divides the complete gate set at a cumulative-log half and retains the lower parent's full collision information.",["pn26"])
edge("locator","upper","restore the omitted band","exact","A and B are the two declared gate bands. Their density budget helps calibrate shortlist depth without resolving every candidate.",["pn26","pn34"])
edge("locator","handover","follow changes of survivor","interpretation","PN26 quiet-state lists and PN41 factor-gated paths offer related navigation views, with different frozen operators and no asserted identity of their scores.",["pn26","pn41"])
edge("field","handover","factor strikes change the route","exact","The natural sieve gates determine which candidate survives each stage. Complete gate coverage resolves the endpoint.",["pn41"])
edge("handover","completion","distinguish route and terminal","hypothesis","The local handover split motivated, but did not validate, PN42's terminal-phase proposal.",["sthalweg","pn42"])
edge("completion","gate","prime becomes a new source","hypothesis","A prime acts as a factor gate for later integers arithmetically; interpreting that as a completed sphere's 2→0 boundary is the PN42 proposal.",["pn42"])
edge("projection","contact","check which view was measured","interpretation","Both require a declared viewing operator. This is a comparison of measurement practice, not a derived equality of prime observables.",["pn9","scope36"])

ROUTES = [
 dict(id="children", title="Follow a child", nodes=["integer","gate","field","childmean","transport"], text="Start at one number. Open a child gate, retain its identity, then follow it through changing parents. Compare the full field with the compressed parent."),
 dict(id="neighbours", title="Across neighbouring primes", nodes=["integer","gap","contact","gapmean","childmean"], text="Move sideways into the two gap identities. Keep the lateral population mean separate from the internal factor-child mean."),
 dict(id="recursive", title="Through a recursive lift", nodes=["wheel","pair","lift","gate"], text="Open a wheel, recover its opposite lanes, then add one new gate. The same reflection rule reconstructs the next wheel."),
 dict(id="ridge", title="Different ridge readings", nodes=["gate","factor","coherence","childmean","gap","gapmean"], text="Ask what coordinate produced the ridge. Synchronization, a factor midpoint, a gap balance and an average of children are distinct addresses."),
 dict(id="prediction", title="Toward the next prime", nodes=["integer","field","locator","upper","handover","completion","gate"], text="The retained child web can locate survivors. Follow what is kept, what the lower parent omits, and the precise definitions still missing from PN42."),
 dict(id="all", title="Whole chart", nodes=[], text="All selected views together. Select any node or connection to inspect its relational address and supporting record. Positions are schematic."),
]

HISTORY = [
 dict(title="A relation transfers to a new wheel", tag="PN1G · frozen transfer", node="wheel", body="The residual relation shape, contraction and ordering of increasingly detailed descriptions passed six registered checks at prime 29. Raw gaps still carried more predictive information than compressed ARA position.", refs=["pn1g"]),
 dict(title="Wrap the gap, then preserve its scale", tag="PN7B → PN9", node="contact", body="The tangent-circle construction is exact. Its first primary fine-grain transfer failed; changing the grain changed the result. The map must keep both shape and scale visible.", refs=["pn9","sgaps"]),
 dict(title="A complete child is more than a label", tag="PN17 → PN20/21 → PN23/26", node="locator", body="Full child fields recovered primes; two tested two-child shortcuts did not. Exact anti-pair reconstruction and the complete lower-parent locator succeeded in narrower, recorded senses.", refs=["capstone","pn17","pn23","pn26"]),
 dict(title="Correct the object without erasing the result", tag="PN36 · scope amendment", node="projection", body="The AI tested a nearest-fivefold quantizer. Dylan meant a continuous projected ruler. The failed frozen result remains about the quantizer; the intended continuous prime-locator claim remains untested.", refs=["scope36","sscope"]),
 dict(title="Open the hidden child asymmetry", tag="PN37 → PN38/39", node="childmean", body="Dylan challenged the near-1 whole reading. The complete child field exposed strong asymmetry; changing histogram resolution also exposed a compulsory 2/B occupancy mean.", refs=["schild","pn37","pn38","pn39"]),
 dict(title="A visual trace becomes an exact transport rule", tag="PN39 → PN40", node="transport", body="The report records Dylan spotting diagonal bands before fitting. The same-file continuation retained structure, and modular phase transport supplied a mechanism. No unseen-prime forecast was established.", refs=["pn39","pn40"]),
 dict(title="Follow the valley, then name the terminal", tag="PN41 → PN42", node="completion", body="The tested local Phi split failed. Dylan then clarified the completed parent / new-source reading. PN42 preserves that proposal with its missing phase, rate and dominant-child rule explicitly unresolved.", refs=["sthalweg","pn41","pn42"]),
]

EXAMPLES = {
    "pairs": {"title":"Three child pairs, one parent reading", "refs":["pn23"], "description":"PN23's smallest worked lift: M=14, new gate q=3. Switch the retained lane pair. The children change, but the exact pair mean stays at 1.",
              "rows":[{"pair":"1 ↔ 13","a":1,"b":1},{"pair":"3 ↔ 11","a":0,"b":2},{"pair":"5 ↔ 9","a":2,"b":0}]},
    "alignment": {"title":"510: shared event, distinct child positions", "refs":["s510"], "description":"A selected four-child example from the record. All four modular phases are zero here. Their factor-space positions are different; each reflected pair closes at 2.",
                  "N":510,"gates":[2,3,5,17],"partners":[255,170,102,30]},
}

# Display coordinates only. Y points up. Heights order the declared local
# composition; they do not assign universal rung numbers or physical dimensions.
# Several nodes are views of the same object and intentionally share a height.
WORLD = {
    'integer': (0, 160, 0, 'Parent address: the chosen number.'),
    'field': (-165, 160, 105, 'Complete retained view of the parent; same height as its integer address.'),
    'childmean': (-320, 160, -60, 'Within-prime compressed view, at the same parent height. The separate pooled interpretation has no additional height assigned here.'),
    'gate': (-120, -180, 0, 'One lower factor-child role beneath the declared parent. Membership in a particular band must still be specified.'),
    'transport': (-355, -180, -145, 'The same child role followed through successive parents; its changing view remains at child height.'),
    'factor': (-80, -65, -280, 'A factor-pair cut inside a factored integer. The intermediate height is schematic, not a measured rung.'),
    'coherence': (105, 160, -290, 'The selected 510 alignment is a parent event of its declared four-child set.'),
    'gap': (290, 160, -70, 'The individual prime-centred gap-pair cut; same height as its tangent representation.'),
    'contact': (415, 160, -260, 'An alternative representation of the gap pair, not a higher parent.'),
    'gapmean': (335, 380, -65, 'Population aggregation above its individual gap-pair readings.'),
    'wheel': (-340, 160, 355, 'One whole wheel above its constituent residue pairs.'),
    'pair': (-355, -70, 320, 'A residue-pair child inside the selected wheel.'),
    'lift': (-110, 380, 330, 'The next whole wheel after a lift. Height records a local recursive step, not a numerical scale ratio.'),
    'locator': (65, 20, 225, 'The complete lower-band parent: a part of the full field, itself containing many gate children.'),
    'upper': (335, 20, 250, 'The complementary upper-band parent, at the same level as lower band A.'),
    'handover': (270, -100, 425, 'A local survivor-path view. This display height is not a validated parent-child rung assignment.'),
    'completion': (195, 160, 430, 'PN42 proposed boundary/new-source view. Its conceptual parent height does not validate the forward rule.'),
    'projection': (465, 160, 75, 'A view-comparison shelf only: no common measured parent hierarchy has been established for this operator.'),
}
for item in NODES:
    x,y,z,note = WORLD[item['id']]
    item['world'] = dict(x=x,y=y,z=z,note=note)

# Only these source-backed local composition orderings are checked as hierarchy.
# Other edges can be lateral views, history, comparisons, or unresolved bridges.
HIERARCHY = [
    dict(parent='integer', child='gate', refs=['schild','pn17']),
    dict(parent='field', child='gate', refs=['pn17']),
    dict(parent='childmean', child='gate', refs=['schild']),
    dict(parent='gapmean', child='gap', refs=['sgaps']),
    dict(parent='wheel', child='pair', refs=['pn23']),
    dict(parent='lift', child='wheel', refs=['pn23']),
    dict(parent='field', child='locator', refs=['pn26']),
    dict(parent='field', child='upper', refs=['pn26']),
]
