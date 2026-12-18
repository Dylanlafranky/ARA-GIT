# Reproducing T491 and T491B

[Findings and sources](README.md) · [Original plan](PLAN.md) · [Follow-up](PLAN_B.md)

Run the commands below from this folder using Python with NumPy, WFDB and Matplotlib. The recorded environment used Python 3.14.2, NumPy 2.4.6, wfdb 4.3.1 and Matplotlib 3.10.9. The workspace interpreter on the original machine is F:/SystemFormulaFolder/.venv_ara_verify/Scripts/python.exe.

## Cached replay

In the original workspace, the deidentified respiration excerpts are in F:/SystemFormulaFolder/_data_cache/fantasia_T491. No other channels are saved. The two commands below use the local cache and do not need the network. The chart command requires a new output directory.

~~~sh
python -B replay.py
python -B figure.py replay_chart
~~~

The full replay writes into a temporary directory, verifies the saved program hashes and compares 25 output files byte for byte. It then truncates the later raw recordings at three warning times per participant, reruns the trailing smoother and the detector and tests whether each ridge forecast can be reproduced. All 25 outputs matched and 60 of 60 prefix checks passed here. Exact file bytes can vary with versions, numerical libraries and source line endings. The stage manifests use SHA-256 hashes to record local inputs. They are not external preregistrations.

## Fresh download

Use a cache location of your choice. These four commands each accept the same cache path. The download calls read the public [Fantasia respiration data](https://physionet.org/content/fantasia/1.0.0/) through WFDB. The chart command above also accepts the cache option.

~~~sh
python -B fetch.py --cache ../fantasia_cache
python -B warmup.py --cache ../fantasia_cache
python -B later_data.py --cache ../fantasia_cache
python -B replay.py --cache ../fantasia_cache
~~~

The second command is for a fresh cache. It validates and handles the one known 0.24 s warmup gap before the standard downloader reads the other 19 later records. The code refuses to replace an existing cached copy. [Initial sample hashes](development/inputs.csv) · [Comparison sample hashes](confirmation/inputs.csv) · [Later sample hashes](shape_later/inputs.csv)

## Reading the outputs

- [motion.py](motion.py) processes the respiratory trace. The detector runs in time order. A rise or fall is defined by a reversal of sufficient height from a running extreme. The first 30 seconds establish scale. A scored excursion starts at or after second 60, needs seven previous turns and ends at a confirmed extreme. All forecast clocks use earlier turns. The later endpoint is used only for scoring, duration and amplitude diagnostics, and the separate completed profiles.
- [test.py](test.py) applies the initial plan. In the scores, main uses a trailing 200 ms mean and a 20% retreat, brief uses 80 ms and 20%, larger uses 200 ms and 30%. High is the peak after a rise, low the trough after a fall. The common-turn comparison is defined for the four main marks. Timings in the CSV files are in seconds relative to the start of the excerpt. A positive error means the estimate was late. The rate fields are fractions. An unavailable crossing is recorded as NaN.
- [shape.py](shape.py) computes participant medians, saves the development fractions and then applies those fractions to the old diameter. Keys rem4, rem9, rem14 and rem19 are the zero-based grid entries for distances 0.25, 0.50, 0.75 and 1.00. The files under shape_revisit reuse the initial f2 interval and those under shape_later use the new interval. At 1.00 the circle and linear timing columns coincide by construction.
- [checks.py](checks.py) resamples people in pairs of methods, checks the selected time rule and tests the extra three-duration baseline. [replay.py](replay.py) provides the full sequence and [figure.py](figure.py) draws the completed movements. Predicted timestamps and the post-turn shape estimates have different information available to them.

