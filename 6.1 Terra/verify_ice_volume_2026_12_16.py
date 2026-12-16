"""Read-only calculation for the 16 December ice note. Python 3.10+, stdlib.
Density in g/cm³, lengths in angstroms, volumes in cubic angstroms per molecule.
The April inputs and additional crystallographic assumptions are distinct.
"""
from ast import parse, Assign, Name, literal_eval
from math import isclose, sqrt
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / 'archive/numbered_tests/115_water_rosetta_stone.py'


def april_values():
    names = {'oo_distance', 'hbonds_per_molecule_ice'}
    found = {}
    for node in parse(SOURCE.read_text(encoding='utf-8-sig')).body:
        if isinstance(node, Assign) and len(node.targets) == 1:
            key = node.targets[0]
            if isinstance(key, Name) and key.id in names:
                assert key.id not in found
                found[key.id] = literal_eval(node.value)
    assert found == {'oo_distance': 2.75, 'hbonds_per_molecule_ice': 4.0}
    return found


def cell(a, c):
    return sqrt(3) * a**2 * c / 2 / 4


def ideal(d):
    a = sqrt(8/3) * d
    c = (8/3) * d
    v = cell(a,c)
    assert isclose(v, 8*d**3/(3*sqrt(3)))
    return v


def main():
    source = april_values()
    # NIST WebBook molecular weight and exact SI Avogadro constant.
    mass = 18.0153 / 6.02214076e23
    liquid, ice = 0.99984, 0.9167  # NIST 0 °C table
    liquid_v = mass * 1e24 / liquid
    d = source['oo_distance']
    print('model | volume per molecule (Å³) | density (g/cm³) | expansion from liquid (%)')
    for label, v in (
        ('Liquid reference',liquid_v),
        ('Ideal Ih with April input',ideal(d)),
        ('Ideal Ih with published near-melting spacing',ideal(2.76)),
        ('Measured cell dimensions',cell(4.523,7.367)),
        ('Ice density reference',mass * 1e24 / ice)
    ):
        density = mass*1e24/v
        assert isclose(v/liquid_v, liquid/density)
        print(f'{label} | {v:.6f} | {density:.7f} | {100*(v/liquid_v-1):.6f}')
    print('Original difference in expansion (percentage points):',
          round(100*(liquid/ice-ideal(d)/liquid_v),6))
    print('Fractional change in equivalent sphere radius (%):',
          round(100*((liquid/ice)**(1/3)-1),6))


if __name__ == '__main__':
    main()
