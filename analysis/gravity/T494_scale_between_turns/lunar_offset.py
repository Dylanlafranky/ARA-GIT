"""T494D. Estimate the origin offset from lunar velocities and a supplied solar reference."""
from scipy.interpolate import CubicHermiteSpline, CubicSpline
from numpy.linalg import norm

from fetch_moon import DATES
from motion import estimate, project, read_vectors, unit, write
from moon import nearest_root, SUN_GM


def update(day):
    tag="Moon"+day[:4]
    _,t,U=read_vectors(tag,velocity=True)
    _,te,W=read_vectors(tag+"_Earth",velocity=True)
    _,_,solar_position=read_vectors(tag+"_Earth",velocity=False)
    return reconstruct(day,t,U,te,W,solar_position)


def reconstruct(day,t,U,te,W,solar_position):
    S=CubicHermiteSpline(te,solar_position,W,extrapolate=False)
    V=CubicSpline(te,W,extrapolate=False)
    u=CubicSpline(t,U,extrapolate=False)
    primitive=u.antiderivative()
    mid=t[len(t)//2]
    initial=estimate(t,U,te,W,far=True)
    if initial["status"]!="ok":
        return [dict(day=day,iteration=0,status=initial["status"])]
    a=initial["t_speed_s"]
    offset=-unit(u(a,1))*initial["estimated_km"]-primitive(a)

    def sun(x):
        return -SUN_GM*x/norm(x,axis=-1,keepdims=True)**3

    output=[]
    for iteration in range(5):
        def r(s):
            return offset+primitive(s)
        high=nearest_root(t,lambda s:r(s) @ u(s),mid)
        ratio=nearest_root(t,lambda s:S(s) @ V(s)/norm(S(s))**2-r(s) @ u(s)/norm(r(s))**2,mid)
        if high is None or ratio is None:
            output.append(dict(day=day,iteration=iteration,status="missing radial turn"))
            break
        output.append(dict(day=day,iteration=iteration,status="ok",
                           estimated_high_km=norm(r(high)),estimated_high_s=high,
                           estimated_ratio=norm(S(ratio))/norm(r(ratio)),
                           ratio_minus_high_min=(ratio-high)/60))
        if iteration==4:
            break

        # Hold the previous offset fixed until both times and the new direction are determined.
        def central(s):
            return u(s,1)- (sun(S(s)+r(s))-sun(S(s)))
        local=nearest_root(t,lambda s:u(s) @ central(s),mid)
        if local is None:
            output.append(dict(day=day,iteration=iteration+1,status="no local crossing"))
            break
        result=project(t,u,V,central,local)
        if result["status"]!="ok":
            output.append(dict(day=day,iteration=iteration+1,status=result["status"]))
            break
        offset=-unit(central(local))*result["estimated_km"]-primitive(local)
    return output


if __name__=="__main__":
    steps=[row for day in DATES for row in update(day)]
    write("lunar_estimates.csv",steps)
    for row in steps:
        print(row["day"],row["iteration"],row["status"],row.get("estimated_high_km"),
              row.get("estimated_ratio"),row.get("ratio_minus_high_min"))

