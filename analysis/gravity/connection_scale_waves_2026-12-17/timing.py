"""Post-result sensitivity to clock alignment, not a fit or a correction."""
import csv
import json
from compare import ARCHIVE, RESULTS, HERE, TAU, load_pair, np, phase_errors

SHIFTS = (-5, 0, 5)


def main():
    lines = (RESULTS / "T439_WAVEFORM_PREDICTIONS_SHA256.txt").read_text().splitlines()
    seals = dict(line.split()[:2] for line in lines[2:] if line.strip())
    entries = json.loads((ARCHIVE / "T439_DOWNLOAD_MANIFEST.json").read_text(encoding="utf-8-sig"))
    rows = []
    for record in entries:
        t, ref, rel = load_pair(record, seals)
        # Keep the same segment and orbital times in every comparison.
        keep = (t >= t[0]+5) & (t <= t[-1]-5)
        u = t[keep]
        cal = u < u[0] + (u[-1]-u[0])/5
        x, y = rel(u).T
        phi = np.unwrap(np.arctan2(y, x))
        last_index = np.flatnonzero(abs(phi[-1] - phi) >= TAU)[-1]
        final = np.arange(u.size) > last_index
        # Reconstruct directly from the unwrapped angle to check the cut implementation.
        z = np.exp(-2j*phi)
        row = {"sxs_id": record["sxs_id"]}
        for shift in SHIFTS:
            errors, _ = phase_errors(z, np.interp(u + shift, t, ref), cal)
            row["whole_%+d" % shift] = np.median(errors[~cal])
            row["last_%+d" % shift] = np.median(errors[final])
        rows.append(row)
    with (HERE / "timing.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    for k in list(rows[0])[1:]:
        print(k, round(float(np.median([r[k] for r in rows])), 4))


if __name__ == "__main__":
    main()
