"""Moving solar centre and moving surface. Standard library. Run with -B."""
import argparse
import json
from math import dist, hypot, tau
from check import AU, DATA, DAY, HERE, RE, SPIN, YEAR, states, stats

GAL_YEARS = 230e6   # NASA Sun Facts, rounded orbital period
SUN_DAYS = (25, 36)   # Equator, high-latitude limit. No actual solid extension.

def add(a,b):
    return tuple(x+y for x,y in zip(a,b))

def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))

def mul(a,k):
    return tuple(x*k for x in a)

def run():
    path=DATA.parents[1]/"T309_GALACTIC_ORBIT_7_5_15_RESULTS.json"
    parent=json.loads(path.read_text(encoding="utf8"))["modern_measured_parent"]
    velocity=mul(parent["unit_ecliptic_j2000"],parent["speed_km_s"])
    assert abs(hypot(*velocity)-parent["speed_km_s"])<1e-9
    year=DAY*YEAR
    n=year/SPIN
    wall=AU+RE
    # Signed turns per year. The contact lies on Earth's far side.
    def spin_if(rate):
        return (wall*rate-AU)/RE
    match=(AU+RE*n)/wall
    assert abs(spin_if(match)-n)<1e-8
    required_speed=match*tau*wall/year
    one_degree_speed=wall*tau/(360*SPIN)
    result={
        "shared_tangent_km_s":hypot(*velocity),
        "fixed_wall_earth_spins_per_year":spin_if(0),
        "galaxy_locked_max_wall_mm_s":wall*tau/(GAL_YEARS*year)*1e6,
        "galaxy_locked_max_change_in_spins_per_year":abs(spin_if(1/GAL_YEARS)-spin_if(0)),
        "solar_spin_if_rigid_wall_km_s":[wall*tau/(t*DAY) for t in SUN_DAYS],
        "required_wall_turns_per_year":match,
        "required_wall_days":YEAR/match,
        "required_wall_speed_km_s":required_speed,
        "required_wall_degrees_per_spin":360*match/n,
        "two_tips_degrees_per_spin":720*match/n,
        "relative_turns_per_year":{"earth_axis":n-match,"earth_sun_line":1-match},
        "residual_for_one_degree_per_spin_m_s":(one_degree_speed-required_speed)*1e3,
        "spin_count_if_exact_two_tip_rule":360*AU/(wall-360*RE)
    }
    assert abs((n-match)*RE+(1-match)*AU)<1e-6
    earth_speeds,moon_speeds,earth_solar,moon_earth=[],[],[],[]
    errors,slips,contacts=[],[],[]
    for e,m in zip(states("earth_sun_vectors.csv"),states("moon_earth_vectors.csv"),strict=True):
        assert e[0]==m[0]
        ve=add(velocity,e[3])
        vm=add(ve,m[3])
        earth_speeds.append(hypot(*ve))
        moon_speeds.append(hypot(*vm))
        earth_solar.append(hypot(*e[3]))
        moon_earth.append(hypot(*m[3]))
        errors.append(max(dist(sub(ve,velocity),e[3]),dist(sub(vm,ve),m[3])))
        # A planar analogue evaluated with the instantaneous 3D centre separation
        # and tangential speed. Axis aligned with the instantaneous orbit normal.
        p,v=e[2],e[3]
        d=hypot(*p)
        vr=sum(x*y for x,y in zip(p,v))/d
        vt=hypot(*sub(v,mul(p,vr/d)))
        required=vt+RE*tau/SPIN
        contacts.append(required*SPIN*360/(tau*(d+RE)))
        slips.append(required-(d+RE)*match*tau/year)
    assert len(errors)==9498 and max(errors)<1e-10
    result.update({
        "earth_speed_galactic_km_s":stats(earth_speeds),
        "moon_speed_galactic_km_s":stats(moon_speeds),
        "earth_speed_solar_km_s":stats(earth_solar),
        "moon_speed_geocentric_km_s":stats(moon_earth),
        "largest_relative_vector_difference_km_s":max(errors),
        "instantaneous_required_wall_rate_deg_per_spin":stats(contacts),
        "slip_for_constant_fitted_rate_km_s":stats(slips)
    })
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    output=json.dumps(run(),indent=2,allow_nan=False)+"\n"
    if args.write:
        (HERE/"moving_parent.json").write_text(output,encoding="utf8")
    print(output,end="")
