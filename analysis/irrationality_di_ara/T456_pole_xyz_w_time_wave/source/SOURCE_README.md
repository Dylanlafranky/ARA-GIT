# T456 sources

## Earth orientation

T456 reuses the exact official IERS EOP 20u24 C04 daily source frozen for T455:

`../../T455_two_clock_polar_motion/source/eopc04_20u24.1962-now.csv`

The T455 checksum is preserved in its result and validation records.

## Earth-system angular momentum

The physical-attribution layer uses public ESMGFZ effective angular momentum files:

- AAM: atmosphere, three-hour sampling;
- OAM: ocean, three-hour sampling;
- HAM: terrestrial hydrology, daily sampling.

Files contain UTC date/MJD followed by mass and motion terms for the three Earth-rotation excitation components. The download script retrieves complete yearly files from 1984 through 2026. Partial current-year overlap is retained only through the last date present in both EOP and the relevant excitation series.

Authoritative documentation:

- https://datacenter.iers.org/productMetadata.php?id=321
- https://rz-vm480.gfz.de/files/ESMGFZ/EAM/ESMGFZ_EAM_Product_Description_Document.pdf

No magnetic-pole data are used. These are geographic Earth-rotation and geophysical-fluid excitation records.

