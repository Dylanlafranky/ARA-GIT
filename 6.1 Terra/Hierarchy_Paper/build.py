"""Build the independent, offline HTML edition. Python 3.10+, standard library only.
Run with --check to compare the saved edition with current inputs without writing.
"""
import argparse
import gzip
import paper_figures
from verify_examples import measurements
from verify_gravity import gravity
import csv
from hashlib import sha256
from html import escape as esc
from io import StringIO
from math import cos, sin, pi, atan2
from pathlib import Path
import re
from statistics import mean
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PAPER = HERE / "ARA_Hierarchy.html"
INDEX = HERE / "sources.csv"
TERRA = "6.1 Terra/"
ROLL = "analysis/gravity/rolling_scale_2026-12-18/"
ARCH = TERRA + "Information_Hierarchy_2026-12-19/"
ANTS = "analysis/ants/T486_fullness/"
RIG = "analysis/connection_scale/T499_connection_without_gravity/"
FLY = "analysis/gravity/T494_scale_between_turns/"
TIME = "analysis/irrationality_di_ara/T463_time_te_ara_cycle_path/"
SPACE = "analysis/irrationality_di_ara/T469_hidden_sphere_time_inversion/"
OCEAN = "TheFormula/23 - Three-tier ENSO state-inflow transport (03-08-26)/"

# First line of interest, counted from 1. For links within the working tree
# we display it separately since file viewers typically ignore line fragments.
APRIL = "journey/transcripts/early_sessions/ARA_Session_Transcript_Apr18-21.txt"
JULY = "FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md"
CIRCLE = "FableConvo/Seperate5.6Convo/WHY_THE_CIRCLE_ARA_CONCEPTUAL_SYNTHESIS_2026-08-10.md"
SPHERE = "FableConvo/Seperate5.6Convo/WHY_THE_SPHERE_ARA_CONCEPTUAL_SYNTHESIS_2026-08-11.md"
LUNAR = "analysis/phi_calibration/data/t308/"
READER = HERE / "ARA_Hierarchy_Reader.html"
AXIOMS = "ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md"
NOTES = TERRA + "ARA_TERRA_WORKING_UNDERSTANDING.md"
RESEARCH = TERRA + "ARA_CONNECTION_SCALE_RESEARCH.md"
HYDROGEN = "analysis/hydrogen/T498_hydrogen_family/"
COILS = "analysis/coupled_springs/T482_quarter_release/"
LADDER = "analysis/physics_ladder/"
TIDES = "analysis/gravity/earth_moon_sun_2026-12-17/"
SPIN = "analysis/gravity/earth_spin_and_orbit_2026-12-19/"
BREATH = "analysis/breath/T491_breath_landmarks/"
QTESTS = "analysis/quantum/"
G1_DIR = "analysis/gravity/connection_scale_G1_2026-12-17/"
LENS = "analysis/irrationality_di_ara/T459_parent_time_imprint_multilens/"
S = {
"cutlevels": ("Two uses of child · following a span and proposing a cause",NOTES,826),
"viewpoint": ("The observer and the proposed whole","FableConvo/SESSION_RECORD_2026-09-10_GEOMETRY_AND_RECALIBRATION.md",28),
"roles": ("A working model of the two phases",RESEARCH,431),
"questions": ("What would distinguish two proposed parents?",TERRA+"ARA_CONNECTION_AND_SCALE_FROM_THE_AXIOMS.md",388),
"twoorbits": ("One perfect circle and two radial clocks","analysis/gravity/orbit_and_tidal_cuts_2026-12-16/derivation.md",25),
"gtrial": ("G1 · withholding a third height",G1_DIR+"README.md",61),
"gpasses": ("G1 · MESSENGER and Mars Express, June records",G1_DIR+"results/orbits.csv",1),
"gturn": ("G1 · estimating distance from velocity",G1_DIR+"README.md",88),
"gturns": ("G1 · July passes and predictions",G1_DIR+"results/turn.csv",1),
"gstandard": ("G1 · direct mechanics comparison",G1_DIR+"README.md",156),
"gground": ("G1 · the short Earth baseline",G1_DIR+"results/earth.csv",1),
"gplan": ("G1 · transfer plan for MAVEN",G1_DIR+"MAVEN_PLAN.md",3),
"greference": ("G1 · Mars gravity and pole inputs",G1_DIR+"SOURCES.md",48),
"gsetup": ("G1 · trajectory metadata and request",G1_DIR+"data/maven/Mars.json",1),
"gstates": ("G1 · MAVEN states, 1–3 June 2016 (compressed CSV)",G1_DIR+"data/maven/Mars.csv.gz",1),
"gmodel": ("G1 · estimating the direction-dependent correction",G1_DIR+"shape.py",21),
"gcode": ("G1 · estimates and scoring",G1_DIR+"maven.py",14),
"gbefore": ("G1 · distance estimates before range scoring",G1_DIR+"results/maven_estimates.csv",1),
"maven": ("G1 · all 22 MAVEN crossings with reference ranges",G1_DIR+"results/maven.csv",1),
"gchecks": ("G1 · audit of the orbital and ground comparisons",TERRA+"Hierarchy_Paper/verify_gravity.py",1),
"marsreplay": ("MAVEN · velocity reconstruction and analytic derivative",TERRA+"Hierarchy_Paper/mars_replay.py",1),
"gframe": ("JPL NAIF · the Mars pole example","https://naif.jpl.nasa.gov/pub/naif/toolkit_docs/MATLAB/req/frames.html",0),
"gfield": ("poliastro · the J₂ acceleration","https://docs.poliastro.space/en/stable/autoapi/poliastro/core/perturbations/index.html#poliastro.core.perturbations.J2_perturbation",0),
"iteration": ("3 July · the process behind the coordinate","FableConvo/SESSION_NOTES_2026-07-02_E_ARC.md",1079),
"journey": ("The journey to Connection and Scale",TERRA+"ARA_JOURNEY_TO_CONNECTION_AND_SCALE.md",14),
"reviewtests": ("Connection and Scale through the tests",TERRA+"ARA_CONNECTION_AND_SCALE_THROUGH_THE_TESTS.md",7),
"earlypapers": ("From the early papers to the parent",TERRA+"ARA_CONNECTION_AND_SCALE_IN_THE_EARLY_PAPERS.md",173),
"bridge": ("Reading the Axiomatic through Connection and Scale",TERRA+"ARA_CONNECTION_AND_SCALE_FROM_THE_AXIOMS.md",15),
"rings": ("Tree rings and the path of successive centres",NOTES,784),
"reverse": ("Axiomatic T3 · recovering discarded information",AXIOMS,501),
"cutguide": ("Spring protocol · six questions before measuring",COILS+"PLAN.md",5),
"criterion": ("A precise criterion for recovering one answer",ARCH+"MATHS.md",5),
"practice": ("From a textbook example to a physical comparison",TERRA+"ARA_TEXTBOOK_AND_MEASUREMENT_PLAN_2026-12-15.md",5),
"phases": ("Axiomatic A6 · the origins and ends of each wave",AXIOMS,167),
"parentarc": ("One parent semicircle and two child phases",NOTES,844),
"twocount": ("Two traversals and one diameter",NOTES,774),
"octaveaxiom": ("Axiomatic A12 · a pure octave",AXIOMS,419),
"generations": ("Spacetime and the measurements within it",RESEARCH,386),
"gradientmix": ("Equal and unequal mixing across scales",NOTES,474),
"process": ("Connection, continuity and the route through children",TERRA+"ARA_CONNECTION_AND_SCALE_FROM_THE_AXIOMS.md",30),
"teaxiom": ("Axiomatic A10 · Te-ARA as the complete account",AXIOMS,269),
"positive": ("Axiomatic · the positive share",AXIOMS,645),
"stereo": ("Two views and a size comparison",RESEARCH,32),
"diwhole": ("Axiomatic A15 · two persistent relations",AXIOMS,527),
"rungs": ("Adding positions and multiplying nested shares",TERRA+"ARA_RUNG_POSITION_AND_PARTICIPATION_2026-12-18.md",7),
"projection": ("Axiomatic A13 · directional projection",AXIOMS,458),
"springcase": ("T482 · equal halves and unequal quarters",COILS+"README.md",5),
"springstudy": ("T482 · saved forecasts",COILS+"results/forecasts.csv",1),
"springpaths": ("T482 · energy histories",COILS+"results/paths.csv",1),
"springevents": ("T482 · release and crossing records at mesh 96",COILS+"results/releases_96.csv",1),
"springcode": ("Interpolating the spring’s first half-storage crossing","analysis/coupled_springs/te_ara_at_half_storage.py",18),
"springhalf": ("Te-ARA at half storage",RESEARCH,214),
"checks": ("Worked examples and additional record checks",TERRA+"Hierarchy_Paper/verify_examples.py",1),
"flowsample": ("Three physical models · retained sample of flows",LADDER+"ARA_CHILD_PARENT_COMPOSITION_BOUNDED_SAMPLE.csv",1),
"hidden": ("Hidden loss in the resistive link",LADDER+"ARA_HIDDEN_OTHER_RESIDUAL_REPORT_2026-07-23.md",54),
"hiddenrows": ("Clean loss simulation · summary",LADDER+"ARA_HIDDEN_OTHER_RESIDUAL_SUMMARY.csv",1),
"twostate": ("A curve with two outcomes",TERRA+"ARA_CONNECTION_AND_SCALE_FROM_THE_AXIOMS.md",110),
"sweeprule": ("Landau–Zener · conventions in the physics crosswalk","ARA_PHYSICAL_LAWS_CROSSWALK.md",1069),
"sweeporigin": ("July · two-level system and definitions","analysis/quantum/LANDAU_ZENER_ARA_CROSSWALK_REPORT_2026-07-23.md",9),
"sweeppath": ("Landau–Zener · instantaneous path","analysis/quantum/LANDAU_ZENER_ARA_PATH.csv",1),
"sweepout": ("Landau–Zener · outcome probabilities","analysis/quantum/LANDAU_ZENER_ARA_OUTCOMES.csv",1),
"sweepref": ("Tokmakoff · Landau–Zener transition probability, §5.5","https://chem.libretexts.org/Bookshelves/Physical_and_Theoretical_Chemistry_Textbook_Maps/Time-Dependent_Quantum_Mechanics_and_Spectroscopy_2025e_%28Tokmakoff%29/05%3A_Adiabatic_Approximation/5.05%3A_LandauZener_Transition_Probability",0),
"atom": ("T498 · the displaced two-electron cut",HYDROGEN+"README.md",81),
"atomrows": ("T498 · computed partitions and controls",HYDROGEN+"partitions.csv",1),
"atomderive": ("Why the two-electron sum follows from counting",ARCH+"MATHS.md",168),
"semicircle": ("Hydrogen and the semicircle",RESEARCH,87),
"oceaninputs": ("T338 · ocean and atmospheric inputs and scaling",OCEAN+"t338_enso_three_tier_transport.py",262),
"breathreport": ("T491 and T491B · signals, comparisons and limitations",BREATH+"README.md",11),
"breathplan": ("T491B · follow-up plan after the first comparison",BREATH+"PLAN_B.md",3),
"breathcalc": ("T491B · timing and scoring code",BREATH+"shape.py",1),
"breathtiming": ("T491B · timing fractions from the development group",BREATH+"shape_train/timing.json",1),
"breathprev": ("T491 · first interval, original comparisons",BREATH+"confirmation/summary.csv",1),
"breathprofile": ("T491B · later profiles per participant",BREATH+"shape_later/profiles.csv",1),
"breathchart": ("T491B · 201 positions on each completed signal",BREATH+"chart/profile.csv",1),
"breathscores": ("T491B · later interval per participant",BREATH+"shape_later/evaluation.csv",1),
"breathaudit": ("T491B · three-duration comparison",BREATH+"validation/audit.csv",1),
"fantasia": ("Peng and Lipsitz · Fantasia Database v1.0.0, PhysioNet","https://physionet.org/content/fantasia/1.0.0/",0),
"breathorigin": ("Iyengar et al. (1996) · original Fantasia study","https://pubmed.ncbi.nlm.nih.gov/8898003/",0),
"physionet": ("Pollard et al. (2026) · PhysioNet as a global platform for biomedical research","https://doi.org/10.1038/s44360-026-00096-z",0),
"tidalnote": ("Sun and Moon · signed radial speeds at the turn",TIDES+"README.md",68),
"tidaltest": ("Sun and Moon · rule before the extra thirty years",TIDES+"VELOCITY_PLAN.md",1),
"tidalspeed": ("Tidal comparison and timing miss",TIDES+"VELOCITY.md",16),
"turns": ("Local and annual lows from 1930 to 2025",TIDES+"results/turn_levels.csv",1),
"finerates": ("Timing sensitivity at the turning points",TIDES+"results/relative_scale.json",1),
"coreaddress": ("Finding the grandchild’s centre from the parent",RESEARCH,400),
"spinoriginal": ("Earth’s spin and orbital advance",SPIN+"README.md",1),
"spinnumbers": ("Earth spin · mean model and trajectory results",SPIN+"summary.json",1),
"movingparent": ("Shared movement and a rotating boundary",SPIN+"MOVING_PARENT.md",1),
"wallfit": ("Moving boundary fit and residuals",SPIN+"moving_parent.json",1),
"spinhistory": ("The 2° proposal and later interpretations",RESEARCH,7),
"arcnote": ("Four arcs, eight distances and two centres",SPIN+"LANDMARKS.md",5),
"arcdata": ("Period errors by cycle, centre and marks",SPIN+"landmark_cycles.csv",1),
"arccode": ("Calculation of the partial orbital periods",SPIN+"landmarks.py",1),
"interiors": ("Two interiors and two tidal directions",TERRA+"ARA_TWO_GRAVITY_CUTS_2026-12-16.md",15),
"neighbourmath": ("Local density and relative acceleration",TERRA+"ARA_GRAVITY_AS_AN_EXPRESSION_OF_SCALE_2026-12-19.md",144),
"universal": ("Axiomatic H2 · universal wave and sphere recursion","ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md",914),
"fractal": ("What is ARA? · the fractal claim","WHAT_IS_ARA.md",123),
"spherewave": ("What is ARA? · the sphere and its unfolding in time","WHAT_IS_ARA.md",513),
"lawmap": ("Physical Laws Crosswalk · scope and evidence labels","ARA_PHYSICAL_LAWS_CROSSWALK.md",7),
"oscillator": ("Hamiltonian mechanics · an ideal mass on a spring","analysis/hamilton/HAMILTON_ARA_HARMONIC_OSCILLATOR_REPORT_2026-07-23.md",8),
"composition": ("One boundary rule in three physical models","analysis/physics_ladder/ARA_CHILD_PARENT_COMPOSITION_REPORT_2026-07-23.md",8),
"flowcounts": ("Flow reconstruction · counts and errors","analysis/physics_ladder/ARA_CHILD_PARENT_COMPOSITION_SUMMARY.csv",1),
"noisereport": ("Controlled noise · loss location and amount","analysis/physics_ladder/O2A1_HIDDEN_OTHER_CONTROLLED_NOISE_REPORT_2026-07-23.md",9),
"noisescore": ("Scoring total loss at the known site","analysis/physics_ladder/o2a1_hidden_other_controlled_noise.py",311),
"noiserows": ("Controlled noise · trial records (compressed CSV)","analysis/physics_ladder/O2A1_HIDDEN_OTHER_CONTROLLED_NOISE_TRIALS.csv.gz",1),
"newtonorigin": ("12 July · La Franchi’s proposed third-law ridge",JULY,1519),
"opposites": ("19 December · Newton’s first and third laws at two scales",TERRA+"ARA_TERRA_WORKING_UNDERSTANDING.md",836),
"diameters": ("August Axiomatic · theorem 2.5 on rotating diameters","ARA_AXIOMATIC_EVIDENCE_RICH_LEGACY_2026-08-03.md",723),
"skaters": ("Physics crosswalk · the two skaters","ARA_PHYSICAL_LAWS_CROSSWALK.md",179),
"newtonlaws": ("NASA Glenn · Newton’s laws of motion","https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/newtons-laws-of-motion/",0),
"forceaccount": ("Foundations · three laws on one force diameter","ARA_FOUNDATIONS_FROM_ESTABLISHED_MECHANICS.md",3890),
"sunearthforce": ("July · Sun and Earth at one astronomical unit","analysis/gravity/GR_NEWTON_ARA_RUNG_CROSSING_REPORT_2026-07-23.md",256),
"centralturn": ("Conserved angular momentum for a central pair","analysis/gravity/scale_connection_2026-12-17/README.md",20),
"movement": ("Scale and the movement shared with a parent",TERRA+"ARA_CONNECTION_SCALE_AND_SPACETIME_2026-12-16.md",291),
"pull": ("Gravity as an expression of Scale",TERRA+"ARA_GRAVITY_AS_AN_EXPRESSION_OF_SCALE_2026-12-19.md",9),
"shell": ("An expanding shell at escape speed",TERRA+"ARA_ESCAPE_AND_THE_SHARED_MOTION_2026-12-16.md",27),
"early": ("Game design and the original question",TERRA+"ARA_EARLY_WORK_2026-12-13.md",11),
"aprilcurve": ("April · a circle carried through time",APRIL,6023),
"circle": ("Why the Circle? · closure and uniform reach",CIRCLE,140),
"waveturn": ("The parent carries the local turn",CIRCLE,274),
"sphere": ("Why the Sphere? · changing orientation",SPHERE,53),
"whole": ("September · whole-identity geometry","analysis/ai_council/ARA_COUNCIL_ROUND_029_WHOLE_IDENTITY_GEOMETRY_FIRST.md",10),
"flip": ("September · the higher flip","analysis/ai_council/ARA_COUNCIL_ROUND_025_GRAVITY_TIME_AND_THE_HIGHER_SCALE_FLIP.md",18),
"settling": ("La Franchi’s clarification · what settles at a flip",TERRA+"ARA_TERRA_WORKING_UNDERSTANDING.md",876),
"traversal": ("La Franchi · connections change as we use them","FableConvo/SESSION_RECORD_2026-09-10_GEOMETRY_AND_RECALIBRATION.md",37),
"willow": ("Q22B · reversal across three steps, frozen rule",QTESTS+"Q22B_WILLOW_FLIP_VERTICAL_PROTOCOL_v1_FROZEN.md",6),
"flipresults": ("Q22B · directional and prediction criteria",QTESTS+"Q22B_WILLOW_FLIP_VERTICAL_RESULTS.json",1),
"flipmetrics": ("Q22B · scores with and without reversal",QTESTS+"Q22B_WILLOW_FLIP_VERTICAL_METRICS.csv",1),
"flipsim": ("Q50–51 · orientation of the path of the centre",QTESTS+"Q50_Q51_EXTERNAL_REVERSAL_REPORT_2026-07-30.md",7),
"headings": ("Q50 · aggregate and individual direction changes",QTESTS+"Q50_SAME_LINEAGE_EXTERNAL_FLIP_RESULTS.json",1),
"reversal": ("Q51 · reversal and complete cycles",QTESTS+"Q51_CROSS_ARCHIVE_EXTERNAL_REVERSAL_RESULTS.json",1),
"light": ("Light and the proposed parent",RESEARCH,433),
"lenspub": ("Tewes et al. · COSMOGRAIL time delays in RX J1131−1231","https://arxiv.org/abs/1208.6009",0),
"lens": ("T459 · light curves, time delays and return",LENS+"T459_FINDINGS.md",11),
"lensrule": ("T459 · conditions for timing transfer",LENS+"FROZEN_PROTOCOL.md",104),
"delays": ("T459 · eight image pairs in three systems",LENS+"results/T459_DELAY_SUMMARY.csv",1),
"lightpaths": ("T459 · time order and shuffled comparisons",LENS+"results/T459_PATH_SHUFFLE_CONTROLS.csv",1),
"lightmethod": ("T459 · endpoint, excursion and area",LENS+"analyze_t459.py",355),
"ridgeview": ("September · one identity’s ridge at another’s boundary","analysis/ai_council/ARA_COUNCIL_ROUND_014_PARENT_RELATIVE_RIDGE_ORIENTATION.md",19),
"seam": ("Axiomatic A9 · endpoints at adjacent scales","ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md",235),
"continuation": ("Axiomatic H3 · what continues after the endpoint","ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md",924),
"portpower": ("T478 · equal power and zero power","analysis/coupled_springs/T478_spring_handover/README.md",48),
"leadchange": ("T480 · the two times in the spring","analysis/coupled_springs/T480_spring_ridge/README.md",11),
"bedrock": ("The path through the soil and the handover",TERRA+"ARA_BEDROCK_AND_THE_HANDOVER_CIRCLE_2026-12-13.md",5),
"julyedge": ("July · the edge as a measurement",JULY,162),
"two": ("What is ARA? · the two counts","WHAT_IS_ARA.md",517),
"gradient": ("July · mixing across the diameter",JULY,1597),
"octave": ("April · two runs as one system",APRIL,6922),
"watershed": ("April · water in the watershed",APRIL,5922),
"exchange": ("April · synchronisation as a system",APRIL,8308),
"edge": ("The edge can become a node",SPHERE,423),
"unpack": ("July · reopening a relation",JULY,4469),
"transfer": ("July · combining child boundaries","analysis/physics_ladder/ARA_CHILD_PARENT_COMPOSITION_REPORT_2026-07-23.md",65),
"scarf": ("Following a pull through a scarf",TERRA+"ARA_WHAT_AN_ACTIVE_CONNECTION_MEASURES_2026-12-14.md",5),
"cogs": ("April · complementary contacts",APRIL,6149),
"memory": ("Different phases at a single receiver",TERRA+"ARA_WHEN_A_PHASE_RETURNS_TO_THE_SAME_VERTEX_2026-12-14.md",101),
"angle": ("The five-sector and six-sector constructions","EnergyRatio/HEX_PENTAGON_ANGLE_HYPOTHESIS.md",66),
"slice": ("July · the observer’s slice","FableConvo/REALITY_SLICE_GEOMETRY_MUSING.md",12),
"alternatives": ("July · two explanations for five",JULY,2160),
"polygon": ("September · polygon formation hypothesis","FableConvo/MUSING_DI_ARA_POLYGON_FORMATION_2026-09-17.md",7),
"corners": ("How turning is distributed",CIRCLE,65),
"parent": ("The proposed parent and flip",TERRA+"ARA_THE_GEOMETRY_OF_SCALE_AND_CONNECTION_2026-12-14.md",51),
"overlap": ("Overlap and participation",TERRA+"ARA_CONNECTION_SCALE_RESEARCH.md",365),
"flymethod": ("T494 · Projection formula",FLY+"METHOD.md",21),
"gone": ("G1 · Two planets", "analysis/gravity/connection_scale_G1_2026-12-17/README.md",11),
"gdata": ("G1 · Surface comparison","analysis/gravity/connection_scale_G1_2026-12-17/results/surface_reference.csv",1),
"atlas": ("May sphere atlas", "TheFormula/10 - Morphed-sphere terrain, watershed & layered-sand (26-05-26)/ara_sphere_atlas_from_wobble.py",132),
"july": ("July geometry discussion, §34","FableConvo/ARA_CONVERSATION_RECORD_2026-07-12_CODEX_GEOMETRY_DRILL.md",2353),
"axiom": ("Axiomatic · A1–A8 and §11, T5","ARA_AXIOMATIC_PROOFS_AND_DOMAIN_SUBSETS.md",52),
"order": ("Connection and Scale · order, flip and pairings",TERRA+"ARA_CONNECTION_SCALE_RESEARCH.md",19),
"new": ("Polarity and the rolling contact",TERRA+"ARA_GRAVITY_AS_AN_EXPRESSION_OF_SCALE_2026-12-19.md",54),
"te": ("Te-ARA allocation","analysis/TE_ARA_CANONICAL_CORRECTION_2026-07-21.md",7),
"di": ("Di-ARA · the two cuts","DI_ARA_PERPENDICULAR_CROSS_RUNG_INFORMATION.md",34),
"geometry": ("Geometry check",TERRA+"Hierarchy_Paper/verify_geometry.py",1),
"records": ("Archive check",TERRA+"Hierarchy_Paper/verify_records.py",1),
"ants": ("T486 · Ant fullness",ANTS+"README.md",7),
"antrows": ("T486 · Direction scores",ANTS+"results/binary.csv",1),
"antevents": ("T486 · Exchanges",ANTS+"results/events.csv",1),
"antdata": ("Baltiansky et al. · Forager movement, eLife","https://elifesciences.org/articles/77659",0),
"saturation": ("Greenwald et al. · Colony food flow, eLife","https://elifesciences.org/articles/31730",0),
"shared": ("The shared and opposed vectors",TERRA+"ARA_WHEN_THE_PARENT_IS_MOVING_2026-12-14.md",13),
"rigplan": ("T499 · Study plan",RIG+"PLAN.md",1),
"rig": ("T499 · Two instruments",RIG+"README.md",7),
"rigrows": ("T499 · Rig cycles",RIG+"results/extra_cycles.csv",1),
"rockrows": ("T499 · Matched rock intervals",RIG+"results/rock_pairs.csv",1),
"uci": ("Helwig et al. · Hydraulic systems, UCI","https://doi.org/10.24432/C5CW21",0),
"rockdata": ("Veltmeijer et al. · Acoustic monitoring, 4TU","https://doi.org/10.4121/21557910",0),
"maths": ("Derivations and counterexamples",ARCH+"MATHS.md",1),
"fly": ("T494 · Two flyby events",FLY+"README.md",11),
"flyrows": ("T494 · Reference comparison",FLY+"comparison.csv",1),
"bearings": ("T494 · Bearing checks",FLY+"bearings.csv",1),
"horizons": ("JPL · Horizons system manual","https://ssd.jpl.nasa.gov/horizons/manual.html",0),
"treefront": ("The edge of Earth and the branching analogy","FableConvo/Seperate5.6Convo/ARA_SESSION_RECORD_FRACTAL_PATH_SPHERE_EARTH_BOUNDARY_2026-08-11.md",797),
"rockladder": ("July · material strength, self-gravity and spin","analysis/vertical_rocks/RUNG_STAIRCASE_RESULT.md",6),
"spinshape": ("July · rotation data and flattening calculation","analysis/vertical_rocks/jump2_rotation_test.py",19),
"rockreview": ("Recheck · fitted split, shared radius and Haumea",TERRA+"ARA_WHAT_CHANGES_WITH_SCALE_2026-12-13.md",70),
"planetshape": ("NASA · self-gravity and the shape of planets","https://science.nasa.gov/exoplanets/what-is-a-planet/",0),
"planetplane": ("NASA · the plane of the planetary orbits","https://science.nasa.gov/universe/stars/planetary-system/",0),
"inclinations": ("12 May · angles between coupled systems","ARA Theory Library 2026-12-03/09_Historical_AI_Memory/Historical_dates_vary/framework_coupling_angle_mapping.md",3),
"solarmap": ("Solar System map · the earlier disk","archive/numbered_tests/127_quantitative_em_binding_chainmail.py",403),
"halodisk": ("July · the galaxy disk and halo analogy","FableConvo/REALITY_SLICE_GEOMETRY_MUSING.md",108),
"axisinherit": ("Inherited spin and the two water cuts",TERRA+"ARA_GRAVITY_AS_AN_EXPRESSION_OF_SCALE_2026-12-19.md",68),
"diskformation": ("Bennett et al. · collapse, rotation and collisions","https://astro.swarthmore.edu/astro94/reading/Bennett_ch%204.pdf#page=11",0),
"obliquity": ("NASA · solar obliquity to the ecliptic","https://nssdc.gsfc.nasa.gov/planetary/factsheet/sunfact.html",0),
"galacticangle": ("T309 · the actual orbital plane as input","analysis/phi_calibration/T309_GALACTIC_ORBIT_7_5_15_REPORT_2026-07-31.md",26),
"sunorbit": ("NASA · the Sun’s orbit around the Milky Way","https://science.nasa.gov/sun/facts/",0),
"earthtrack": ("Earth relative to Sun · daily positions",LUNAR+"earth_sun_vectors.csv",1),
"moontrack": ("Moon relative to Earth · daily positions",LUNAR+"moon_earth_vectors.csv",1),
"earthmeta": ("JPL · Earth target, centre and axes",LUNAR+"earth_sun_horizons_raw.txt",9),
"moonmeta": ("JPL · Moon target, centre and axes",LUNAR+"moon_earth_horizons_raw.txt",9),
"phase": ("Return to the same vertex",TERRA+"ARA_WHEN_A_PHASE_RETURNS_TO_THE_SAME_VERTEX_2026-12-14.md",88),
"cycleplan": ("T463 · Study plan",TIME+"FROZEN_PROTOCOL.md",33),
"cycle": ("T463 · Cycle order",TIME+"T463_FINDINGS.md",5),
"cyclerows": ("T463 · Completion scores",TIME+"results/T463_CLOSURE_METRICS.csv",1),
"celldata": ("Single-cell senescence dataset · Dryad","https://doi.org/10.5061/dryad.m5576kb",0),
"scourplan": ("T469 · Study plan",SPACE+"FROZEN_PROTOCOL.md",39),
"scour": ("T469 · Scour geometry",SPACE+"T469_FINDINGS.md",5),
"scourrows": ("T469 · Model scores",SPACE+"results/T469_MODEL_METRICS.csv",1),
"numpiers": ("University of Porto · NUMPIERS database","https://fe.up.pt/numpiers/NUMPIERSDB/doku.php?id=start",0),
"tusi": ("Weisstein · Hypocycloid, MathWorld","https://mathworld.wolfram.com/Hypocycloid.html",0),
"roll": ("Rolling without slip",ROLL+"README.md",30),
"rollcode": ("Rolling model · positions",ROLL+"check.py",25),
"ocean": ("T338 · Monthly coordinates",OCEAN+"T338_ENSO_THREE_TIER_TRANSPORT_COORDINATES.csv",548),
"oceancode": ("T338 · Sign and share definitions",OCEAN+"t338_enso_three_tier_transport.py",283),
"windows": ("Three-month comparisons",TERRA+"ARA_CONNECTION_SCALE_RESEARCH.md",244),
"summary": ("Archived numerical review",ARCH+"checks.csv",1),
"catalog": ("Hierarchy evidence by level",ARCH+"EVIDENCE.md",1)
}

def rows(key):
    with (ROOT/S[key][1]).open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def table(caption,columns,items,total=None):
    def row(values,tag="td"):
        return "<tr>"+"".join(f"<{tag}>{esc(str(v))}</{tag}>" for v in values)+"</tr>"
    data="".join(row(item) for item in items)
    foot="<tfoot>"+row(total)+"</tfoot>" if total else ""
    return (f"<table><caption>{esc(caption)}</caption><thead>{row(columns,'th')}</thead>"
            f"<tbody>{data}</tbody>{foot}</table>")

def make_tables():
    data={}
    m1,m2=rows("gdata")[:2]
    require([r["body"] for r in (m1,m2)]==["Mercury","Mars"] and
            [round(float(r["g0"]),3) for r in (m1,m2)]==[3.702,3.728] and
            float(m1["C_s2"])>float(m2["C_s2"]) and
            float(m1["july_connection"])<float(m2["july_connection"]),"G1 ordering changed")
    ant={(r["exp"],r["rule"]):r for r in rows("antrows") if r["mode"]=="all"}
    base=[ant[e,"relative_call"] for e in "ABC"]
    alt=[ant[e,"prior_call"] for e in "ABC"]
    require(sum(int(x['correct']) for x in base)==339,"T486 direction count changed")
    data["anttable"]=table("Direction of the next change of bin · balanced accuracy",
        ["Experiment","Changes","ARA ridge","Forager > 0.45"],
        [(x["exp"],x["moves"],f"{float(x['balanced']):.2%}",f"{float(y['balanced']):.2%}")
          for x,y in zip(base,alt)],
        ["All three",sum(int(x["moves"]) for x in base)]+
        [f"{mean(float(x['balanced']) for x in group):.2%}" for group in (base,alt)])
    fly=[r for r in rows("flyrows") if float(r["spacing_s"])==10]
    bearings=rows("bearings")
    require(len(fly)==len(bearings)==5 and max(abs(float(x["error_pct"])) for x in fly)<.05,
            "T494 reconstruction changed")
    misses=[abs(float(x["fixed_error_pct"])) for x in bearings]
    require([round(min(misses),2),round(max(misses),2)]==[2.73,85.08] and
            max(abs(float(x["both_at_fixed_error_pct"])) for x in bearings)<.065,"T494 bearing check")
    data["flytable"]=table("Distance from Earth’s centre at closest approach",
        ["Visit","Estimate (km)","JPL (km)","Error"],
        [(x["mission"].replace("Rosetta","Rosetta "),f"{float(x['estimate_km']):,.2f}",
         f"{float(x['reference_km']):,.2f}",f"{float(x['error_pct']):+.4f}%".replace("-","−")) for x in fly])
    clock={r["method"]:r for r in rows("cyclerows") if r["cohort"]=="Holdout Cell 1"}
    keys=["relation","clock","length"]
    require(all(int(clock[k]["cycles"])==3621 for k in keys) and
            [round(float(clock[k]["closure_mae"]),3) for k in keys]==[.750,.672,.589],"T463 holdout check")
    data["clocktable"]=table("3,621 held-out cycles · smaller error is better",
        ["Measure","Mean absolute distance from 2 at division"],
        [(label,f"{float(clock[key]['closure_mae']):.3f}") for key,label in
          zip(keys,["Relation path","Elapsed time","Cell length"])])
    scour={r["model"]:float(r["holdout_rmse_m"]) for r in rows("scourrows")}
    s,p,n=[scour[m] for m in ("fixed hidden sphere","paraboloid","no-growth baseline")]
    require(round(p-s,5)==.00077 and round(100*(1-s/n),1)==42.6,"T469 margins changed")
    data["scourtable"]=table("Five held-out experiments · smaller error is better",
        ["Model","Root mean square error in rim radius"],
        [(label,f"{val:.5f} m") for label,val in zip(["Sphere","Paraboloid","Constant radius"],[s,p,n])])
    enso=[r for r in rows("ocean") if "2025-07-01"<=r["date"]<="2025-09-01"]
    require(len(enso)==3,"T338 example missing")
    data["ensotable"]=table("T338 · La Niña side, July to September 2025",
         ["Month","Parent","Child","Larger share"],
         [(m,f"{float(x['ara_parent']):.0f}",f"{float(x['ara_la_child']):.3f}",
          "Atmosphere" if float(x['ara_la_child'])>1 else "Ocean") for m,x in
          zip(["July","August","September"],enso)])
    more = measurements()
    gravity_stats = gravity()
    data["marsfigure"] = paper_figures.mars(rows("maven"))
    data["marstable"] = table("Distance error medians · kilometres",
        ["Pull","Passes","Signed, sphere","Absolute, sphere","Absolute, with J₂"],
        [(label,n,f"{signed:+.2f}".replace("-", "−"),f"{before:.2f}",f"{after:.2f}") for
         label,(_,n,signed,before,after) in zip(["Rising","Falling","All"],gravity_stats)])
    data["springtable"] = table("Central turns 4 and 5 at half storage",
        ["Initially more at","Pair reading","Share of whole","Pair + rest"], more["spring"])
    data["flowtable"] = table("Mean absolute error on the outer balance",
        ["System","Simple mean","Weighted mean","Corrected"], more["physics"])
    data["breathtable"] = table("Timing the next turn · 20 people in the later interval",
        ["Rule","Hit rate","People for whom separate timing won"], more["breath"])
    data["arctable"] = table("Mean absolute period error in minutes · 25 matched orbits",
        ["Inputs","Earth","Earth–Moon centre"], more["sky"])
    return data

def icon(n):
    verts=[(32+24*cos(2*pi*i/n-pi/2),32+24*sin(2*pi*i/n-pi/2)) for i in range(n)]
    if n==1:
        verts=[(32,32)]
    if n==2:
        verts=[(8,32),(56,32)]
    shape='<svg viewBox="0 0 64 64" aria-hidden="true">'
    if n>1:
        coords=' '.join(f'{x:.3f},{y:.3f}' for x,y in verts)
        shape+='<circle cx="32" cy="32" r="24" stroke="var(--rule)" fill="none"/>'
        shape+=f'<polygon points="{coords}" stroke="currentColor" stroke-width="1.8" fill="none"/>'
    if n in (4,6):
        for v in (verts[::2], verts[1::2]):
            coords=' '.join(f'{x:.3f},{y:.3f}' for x,y in v)
            shape+=f'<polygon points="{coords}" stroke="var(--rust)" stroke-width="1.35" fill="none"/>'
    for x,y in verts:
        shape+=f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{5 if n==1 else 3}" fill="currentColor"/>'
    return shape+'</svg>'

def route_figure(n):
    """Follow the same role on alternate visits, with the original route behind it."""
    from math import gcd
    vertices=[(70+49*cos(2*pi*k/n-pi/2),68+49*sin(2*pi*k/n-pi/2)) for k in range(n)]
    groups=[[(start+2*i)%n for i in range(n//gcd(2,n))] for start in range(gcd(2,n))]
    description={3:"One triangle",4:"Two diameters",5:"One star",6:"Two triangles"}[n]
    label={3:"Shared sites",4:"Two sites each",5:"Shared sites",6:"Three sites each"}[n]
    def path(points,colour,width,dash=""):
        xy=" ".join(f"{vertices[j][0]:.3f},{vertices[j][1]:.3f}" for j in points)
        kind="polyline" if len(points)==2 else "polygon"
        return f'<{kind} points="{xy}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linejoin="round" {dash}/>'
    drawing=path(range(n),"var(--rule2)",1.4)
    for j,group in enumerate(groups):
        ink="var(--sea)" if not j else "var(--rust)"
        dash='stroke-dasharray="6 3"' if j else ""
        drawing+=path(group,ink,2.7,dash)
    for j,(x,y) in enumerate(vertices):
        ink="var(--rust)" if n%2==0 and j%2 else "var(--sea)"
        drawing+=f'<circle cx="{x:.3f}" cy="{y:.3f}" r="4" fill="{ink}"/>'
        # Place the label beyond the vertex, away from all chords.
        tx,ty=70+(x-70)*1.26,68+(y-68)*1.26
        drawing+=f'<text x="{tx:.3f}" y="{ty:.3f}" fill="var(--ink)" font-size="12" text-anchor="middle" dominant-baseline="central">{j+1}</text>'
    route=" → ".join(str(i+1) for i in groups[0]+[0])
    return (f'<div class="pathcell"><b>{n} points</b>'
            f'<svg viewBox="0 -4 140 143" role="img" aria-label="Phase A follows {route}">{drawing}</svg>'
            f'<strong>{description}</strong><small>{label}</small></div>')

def lunar_figure():
    """Project the same 366 lunar positions about two origins on fixed ecliptic axes."""
    def positions(key):
        start = 2460676.5  # 2025-01-01 00:00 TDB
        sample = [r for r in rows(key) if start <= float(r["jd_tdb"]) <= start + 365]
        require([float(r["jd_tdb"]) for r in sample] == [start+i for i in range(366)],
                f"Missing or reordered 2025 daily positions in {key}")
        return [complex(float(r["x_km"]), float(r["y_km"])) for r in sample]

    def turns(path):
        cumulative = [0.]
        for a, b in zip(path, path[1:]):
            step = a.conjugate() * b
            cumulative.append(cumulative[-1] + atan2(step.imag, step.real) / (2*pi))
        return cumulative

    earth = positions("earthtrack")
    local = positions("moontrack")
    solar = [e + m for e, m in zip(earth, local)]
    distant_turns, local_turns = turns(solar), turns(local)
    require(round(distant_turns[-1], 5) == 0.99915 and round(local_turns[-1], 5) == 13.36885,
            "Lunar turn counts differ from the manuscript")
    require(all(a < b for a,b in zip(distant_turns, distant_turns[1:])), "Solar longitude reversal")

    def trace(key, points, ink):
        coords = " ".join(f"{x:.3f},{y:.3f}" for x, y in points)
        x, y = points[-1]
        return (f'<polyline id="{key}Track" fill="none" stroke="{ink}" points="{coords}"/>'
                f'<circle id="{key}Dot" cx="{x:.3f}" cy="{y:.3f}" r="5" fill="var(--rust)" '
                'stroke="var(--paper)" stroke-width="1.5"/>')

    def orbit(key, name, path, counts, extent, unit):
        points = [(110+96*z.real/extent, 110-96*z.imag/extent) for z in path]
        angles = " ".join(f"{v:.8f}" for v in counts)
        return f"""<div class="moonview">
<strong>{name} at centre</strong>
<svg viewBox="0 0 220 220" role="img" aria-label="Moon’s projected path relative to the {name}">
<path d="M8 110H212 M110 8V212" stroke="var(--rule)" stroke-dasharray="2 4"/>
<circle cx="110" cy="110" r="5" fill="var(--ink)"/>
{trace(key,points,"var(--sea)")}
</svg>
<output for="moonDay" id="{key}Turns" data-counts="{angles}">{counts[-1]:.3f} turns</output>
<small>{unit}</small></div>"""

    # X displacement after removing Earth's motion, in a fixed direction.
    offset = [(7+586*i/365, 45-35*(s-e).real/410000)
              for i,(s,e) in enumerate(zip(solar,earth))]
    return f"""<figure class="lunarcuts">
<figcaption><b>Figure 9</b> &nbsp; The Moon over the same 365 days</figcaption>
<div class="moonviews">
{orbit('solar','Sun',solar,distant_turns,155000000,'≈ 150 million km from centre')}
{orbit('local','Earth',local,local_turns,410000,'≈ 385 thousand km from centre')}
</div>
<div class="moonstrip">Moon’s sideways displacement after subtracting Earth’s motion</div>
<svg viewBox="0 0 600 90" role="img" aria-label="Thirteen cycles of the Moon’s horizontal displacement relative to Earth. The dotted line marks zero.">
<path d="M7 45H593" stroke="var(--rule2)" stroke-dasharray="3 4"/>
<path id="moonGuide" d="M0 2V88" transform="translate(593 0)" stroke="var(--rust)"/>
{trace('offset',offset,'var(--sea)')}
</svg>
<div class="moonday"><label for="moonDay">Follow one date</label><output id="moonDate" for="moonDay">1 Jan 2026</output></div>
<input type="range" id="moonDay" min="0" max="365" value="365" step="1" aria-valuetext="1 Jan 2026"/>
<p class="fine">The rust dots mark the same date. Each view has its own distance scale. The paths show the full year, and the counts start on 1 January 2025. The centre dots mark positions only.</p>
</figure>"""


def validate_registry():
    """Detect a duplicate literal key before the corresponding paper can ship."""
    import ast
    script = ast.parse(Path(__file__).read_text(encoding="utf8"))
    node, = [stmt.value for stmt in script.body if isinstance(stmt,ast.Assign)
             and isinstance(stmt.targets[0],ast.Name) and stmt.targets[0].id == "S"]
    keys = [ast.literal_eval(k) for k in node.keys]
    require(len(keys) == len(set(keys)), "Repeated citation key in source catalogue")
    require(all(re.fullmatch("[a-z]+", k) for k in keys), "Invalid source key")


def mobile_table(match):
    """Keep the table and its headers. Expose labels visually when rows stack."""
    html = match.group(0)
    columns = re.findall(r"<th>([^<]+)</th>",html)
    require(columns, "Missing simple column headers")
    html = html.replace("<th>",'<th scope="col">')
    width = len(columns)
    if 'class="short-table"' in html or (width<4 and 'class="lefttable"' not in html):
        return html
    def row(match):
        cells = re.findall(r"<td>(.*?)</td>",match.group(0),re.S)
        if not cells:
            return match.group(0)
        require(len(cells)==width, "Unexpected cell count in compact table")
        return "<tr>"+"".join(f'<td data-label="{label}">{value}</td>'
                              for label,value in zip(columns,cells))+"</tr>"
    html=html.replace("<table",'<table data-compact="true"',1)
    return re.sub(r"<tr>.*?</tr>",row,html,flags=re.S)


def check_source(path, line, fingerprints):
    """Validate the referenced text line. Hash the original bytes even for gzip inputs."""
    file = ROOT / path
    if path not in fingerprints:
        fingerprints[path] = sha256(file.read_bytes()).hexdigest()
    opener = gzip.open if file.suffix == ".gz" else open
    with opener(file, "rb") as stream:
        content = next((raw for i,raw in enumerate(stream,1) if i==line),b"")
    require(content.strip(), f"Missing or empty line {line} in {path}")
    return fingerprints[path]


def edition(portable=False, *, tables=None, fingerprints=None):
    replacements = make_tables() if tables is None else dict(tables)
    if fingerprints is None:
        fingerprints = {}
    replacements["rings"]=paper_figures.ring_example()
    replacements["wave"]=paper_figures.wave()
    replacements["rungdiagram"]=paper_figures.rungs()
    replacements["breathplot"]=paper_figures.breath(rows("breathchart"))
    replacements["sixth"]=paper_figures.sixth()
    replacements["sourceguide"]=("This reading edition contains all the figures, results and evidence panels. "
        "Archive entries are locators in the ARA repository. The underlying records are separate. "
        "External links open published background material and data." if portable else
        "Archive links open original records in this checkout. External links lead to published background material and data. "
        "The reading edition can travel without the checkout.")
    replacements["lunarcuts"]=lunar_figure()
    replacements["routes"]="".join(route_figure(n) for n in range(3,7))
    replacements.update({f"icon{i}":icon(i) for i in range(1,7)})
    paper=(HERE/"layout.html.in").read_text(encoding="utf8")
    manuscript=(HERE/"manuscript.html.in").read_text(encoding="utf8")
    refs={}
    use={}
    def reference(m):
        items=[]
        for k in m.group(1).split(","):
            title,_,_=S[k]
            number=refs.setdefault(k,len(refs)+1)
            use[k]=use.get(k,0)+1
            items.append(f'<a id="cite-{k}-{use[k]}" href="#src-{k}">[{number}] {esc(title)}</a>')
        return '<div class="cites" aria-label="Sources">'+" ".join(items)+'</div>'
    text=re.sub(r'\[\[refs:([a-z,]+)\]\]',reference,manuscript)
    require(set(S)==set(refs),f"Uncited records {set(S)-set(refs)}")
    listing=[]
    buffer=StringIO(newline="")
    writer=csv.writer(buffer,lineterminator="\n")
    writer.writerow(["number","key","source","path_or_url","start_line","sha256_file_bytes"])
    for key,num in refs.items():
        title,path,line=S[key]
        if line:
            fingerprint=check_source(path,line,fingerprints)
            display_path = "../"+path.removeprefix(TERRA) if path.startswith(TERRA) else path
            href=quote(display_path if path.startswith(TERRA) else "../../"+path,safe="/")
            kind="Archive"
            note=f"{display_path} · line {line}"
        else:
            fingerprint=""
            href=path
            kind="External"
            note=path
        writer.writerow([num,key,title,path,line or "",fingerprint])
        if portable and line:
            item=f'<b>{esc(title)}</b>'
            note=f"{path} · line {line}"
        else:
            item=f'<a href="{esc(href)}" target="_blank" rel="noopener noreferrer">{esc(title)}</a>'
        listing.append(f'<li id="src-{key}" value="{num}"><span>{kind}</span>{item}'
          f'<small>{esc(note)}</small><a class="back" href="#cite-{key}-1">Return to citation ↑</a></li>')
    replacements["register"]="\n".join(listing)
    replacements["count"]=str(len(refs))
    for k,value in replacements.items():
        require("[["+k+"]]" in text, "Missing placeholder "+k)
        text=text.replace("[["+k+"]]",value)
    text=re.sub(r"<table\b.*?</table>",mobile_table,text,flags=re.S)
    html=paper.replace("[[body]]",text)
    require("[[" not in html,"Unfilled template field")
    ids=re.findall(r' id="([^"]+)"',html)
    require(len(ids)==len(set(ids)),"Duplicate anchors")
    for link in re.findall(r'href="#([^"]+)"',html):
        require(link in ids,f"Missing anchor {link}")
    require(html.count("<details") == html.count("</details>"), "Unbalanced disclosures")
    if portable:
        require(not re.search(r'href="(?!#|https://)',html), "Local link in reading edition")
    return html,buffer.getvalue()


def build():
    validate_registry()
    tables, fingerprints = make_tables(), {}
    archive,index = edition(tables=tables, fingerprints=fingerprints)
    portable,check_index = edition(portable=True, tables=tables, fingerprints=fingerprints)
    require(index == check_index, "Different sources in the two editions")
    return {PAPER:archive,READER:portable,INDEX:index}

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check",action="store_true",help="Compare without writing any files")
    args=cli.parse_args()
    for file,content in build().items():
        if args.check:
            require(file.read_text(encoding="utf8")==content,f"{file.name} is stale")
        else:
            file.write_bytes(content.encode("utf8"))
        print(("Checked" if args.check else "Built"),file.name)
    print("Validated calculations, record locations and anchors.")

if __name__=="__main__":
    main()
