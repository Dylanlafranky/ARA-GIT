"""Small, inline geometry and profile figures for both offline editions."""
from math import cos, pi


def ring_example():
    def cross_section(shift, label, first, second, alternative):
        cx = 110+10*shift
        return f"""<div class="treecase">
<h4>{label}</h4>
<svg viewBox="0 0 220 194" role="img" aria-label="{alternative}">
<circle cx="110" cy="96" r="80" fill="#e2f1eb" stroke="var(--sea)" stroke-width="2.5"/>
<circle class="inner-year" cx="{cx}" cy="96" r="60" fill="#f8e7d5" stroke="var(--rust)" stroke-width="2.3"/>
<circle cx="110" cy="96" r="40" fill="var(--paper)" stroke="var(--rule2)" stroke-width="1.6"/>
<path d="M12 96H208M110 5V188" stroke="var(--muted)" stroke-width="1" stroke-dasharray="4 4"/>
<circle cx="110" cy="96" r="3.6" fill="var(--ink)"/>
<g class="inner-year" fill="none" stroke="var(--rust)" stroke-width="2">
<circle cx="{cx}" cy="96" r="6"/>
<path d="M{cx-60} 88v16M{cx+60} 88v16"/>
</g></svg>
<div class="treevals"><span>Year 1</span><b>{first}</b><span>Year 2</span><b>{second}</b></div>
</div>"""
    return f"""<figure id="rings" class="rings">
<figcaption><b>Figure 1</b> &nbsp; The boundary that keeps a memory</figcaption>
<div class="ringgrid">
{cross_section(0, "Even growth", "2 left · 2 right", "2 left · 2 right", "Even annual growth. All three circles are concentric.")}
{cross_section(1, "Uneven growth", "1 left · 3 right", "3 left · 1 right", "The first new ring has its centre 1 mm to the right. The outer ring returns to the original centre.")}
</div>
<div class="ringkey"><span><i></i>Start</span><span><i></i>After one year</span><span><i></i>After two years</span></div>
<div class="interact ringui"><button type="button" id="hideRings" aria-controls="rings" aria-pressed="false">Hide the first ring</button><span id="ringHint" role="status">Follow the small open circle at the centre.</span></div>
<p class="fine">Growth in millimetres along the horizontal line. The dot fixes the starting centre. Both trunks start at 8 mm across and finish at 16 mm. These are illustrative dimensions.</p>
</figure>"""


def wave():
    def height(deg):
        return 131+86*cos(deg*pi/180)
    def px(deg):
        return 32+deg*1.3
    def path(start, stop, colour):
        xy = " ".join(f"{px(a):.2f},{height(a):.2f}" for a in range(start,stop+1))
        return f'<polyline points="{xy}" fill="none" stroke="{colour}" stroke-width="4" stroke-linecap="round"/>'
    guides = "".join(f'<path d="M{px(a):g} 30V224"/>' for a in (90,180,270))
    labels = "".join(f'<text x="{px(a):g}" y="247">{a}°</text>' for a in range(0,361,90))
    dots = "".join(f'<circle cx="{px(a):g}" cy="{height(a):g}" r="4"/>' for a in range(0,361,90))
    return f"""<figure class="wave">
<figcaption><b>Figure 2</b> &nbsp; One turn on two levels</figcaption>
<svg viewBox="0 0 532 259" role="img" aria-label="The mark’s horizontal reading goes from 0 to 1 to 2 and returns to 0. The two child spans meet at 1 on the rising half.">
<g stroke="var(--rule2)" stroke-dasharray="4 5" fill="none">{guides}<path d="M32 45H500M32 131H500M32 217H500"/></g>
<g fill="var(--ink)" font-size="16" text-anchor="middle">
<text x="12" y="51">2</text><text x="12" y="137">1</text><text x="12" y="223">0</text>
<text x="149" y="18" font-weight="600">Parent A · out</text><text x="383" y="18" font-weight="600">Parent B · back</text>
<text x="87" y="113" fill="var(--sea)" font-weight="600">Child A</text><text x="206" y="155" fill="var(--rust)" font-weight="600">Child B</text>{labels}</g>
{path(0,90,"var(--sea)")}{path(90,180,"var(--rust)")}{path(180,360,"var(--ink)")}
<g fill="var(--paper)" stroke="var(--ink)" stroke-width="1.9">{dots}</g>
<g id="wavePoint" transform="translate(188 88)"><circle r="9" fill="var(--paper)" stroke="var(--ink)" stroke-width="2"/><circle r="4" fill="var(--rust)"/></g>
</svg>
<div class="waveread"><label for="waveAngle">Turn <output id="waveDegree" for="waveAngle">120°</output></label><span>Position <output id="waveValue" for="waveAngle">1.500</output></span></div>
<input id="waveAngle" type="range" min="0" max="360" step="1" value="120">
<p class="waveinfo" id="waveInfo">The parent is still in Phase A. The second child, B, has begun.</p>
<p class="fine">Height on the graph is horizontal position on the wheel. Each quarter turn spans 90°. The two child labels describe the outward half.</p>
</figure>"""


def rungs():
    def bar(left,right,name,value,ink):
        return f"""<div class="rungrow"><div class="runglabel">{name}</div>
<div class="rungrule"><span style="left:{left}%;width:{right-left}%;color:{ink}"><b>{value}</b></span></div></div>"""
    return f"""<figure class="rungs">
<figcaption><b>Figure 4</b> &nbsp; One local midpoint, three addresses</figcaption>
<div class="rungaxis"><div></div><div><span>0</span><span>0.5</span><span>1</span><span>1.5</span><span>2</span></div></div>
{bar(0,100,'Parent','1','var(--ink)')}
{bar(50,100,'Child','1.5','var(--sea)')}
{bar(75,100,'Grandchild','1.75','var(--rust)')}
<p class="fine">The vertical tick in each span marks its own 1. All three addresses use the parent’s ruler. Following the left branch twice gives 0.25.</p>
</figure>"""

def sixth():
    """The sixth point is at half height in print and without scripting."""
    return """<figure class="sixth">
<figcaption><b>Figure 6</b> &nbsp; The first five points stay fixed</figcaption>
<div class="sixth-grid">
<svg viewBox="0 0 290 250" role="img" aria-labelledby="sixTitle sixDesc">
<title id="sixTitle">Two triangles in the same six observations</title>
<desc id="sixDesc">Triangle A joins points 1, 3 and 5. Triangle B joins 2, 4 and 6. The dashed outline is the regular hexagon. Point 6 starts halfway towards the base, halving the area of B.</desc>
<path d="M145 30L228.13844 78V174L145 222L61.86156 174V78Z" stroke="var(--rule2)" stroke-width="1.5" stroke-dasharray="5 5" fill="none"/>
<path d="M228.13844 78L145 222L61.86156 78Z" stroke="var(--sea)" fill="var(--sea)" fill-opacity=".12" stroke-width="2.4"/>
<path d="M145 30V174" stroke="var(--rust)" stroke-width="1.4" stroke-dasharray="3 4" fill="none"/>
<circle cx="145" cy="30" r="7" fill="var(--paper)" stroke="var(--rust)" stroke-width="1.5"/>
<path id="triangleB" d="M61.86156 174L145 102L228.13844 174Z" stroke="var(--rust)" fill="var(--rust)" fill-opacity=".14" stroke-linejoin="round" stroke-width="2.5"/>
<g fill="var(--sea)"><circle cx="228.13844" cy="78" r="11"/><circle cx="145" cy="222" r="11"/><circle cx="61.86156" cy="78" r="11"/></g>
<g fill="var(--rust)"><circle cx="228.13844" cy="174" r="11"/><circle cx="61.86156" cy="174" r="11"/></g>
<g font-size="14" font-weight="650" text-anchor="middle" fill="white">
<text x="228.13844" y="83">1</text><text x="228.13844" y="179">2</text><text x="145" y="227">3</text><text x="61.86156" y="179">4</text><text x="61.86156" y="83">5</text>
<g id="cornerSix" transform="translate(145 102)"><circle r="12" stroke="var(--paper)" stroke-width="2" fill="var(--rust)"/><text y="5">6</text></g></g>
</svg>
<div class="corner-read">
<div><b>Area of A &nbsp; · &nbsp; 1, 3, 5</b><span>100%</span></div>
<div><b>Area of B &nbsp; · &nbsp; 2, 4, 6</b><output id="areaB" for="cornerHeight">50%</output></div>
<div class="interact height-control"><label for="cornerHeight">Height of point 6 above its base</label>
<input id="cornerHeight" type="range" min="25" max="100" value="50" step="1">
<div><button data-height="50">Half height</button><button data-height="100">Regular</button></div></div>
</div></div>
<p class="fine">Each area is relative to its value in the regular hexagon, shown in outline. The base from 2 to 4 stays fixed. Half the height gives half the area. The order of visits does not change.</p>
</figure>"""


def mars(data):
    """Each segment joins the two signed errors on one crossing."""
    def group(label, title, tone):
        selection = [r for r in data if r["branch"] == label]
        def y(km):
            return 121 - 5.5*km
        ticks = []
        for v in (16,8,0,-8,-16):
            label_text = f"{v:+}" if v else "0"
            edge = "var(--rule)" if v else "var(--rule2)"
            ticks.append(f'<path d="M45 {y(v)}H295" stroke="{edge}" stroke-width="{1 if v else 1.55}"/>'
                         f'<text fill="var(--muted)" text-anchor="end" x="37" y="{y(v)+4.5}">{label_text.replace("-", "−")}</text>')
        paths = []
        for r in selection:
            old = float(r["S_km"])-float(r["range_km"])
            new = float(r["corrected_km"])-float(r["range_km"])
            paths.append(f'<g class="mavenpair" data-cross="{int(r["sample"])}">'
                         f'<title>{r["tdb"]} TDB · {old:+.2f} km to {new:+.2f} km</title>'
                         f'<path d="M75 {y(old):.4f}L257 {y(new):.4f}" stroke="{tone}" stroke-width="1.6" opacity=".56"/>'
                         f'<circle cx="75" cy="{y(old):.4f}" r="3.2" fill="var(--paper)" stroke="{tone}" stroke-width="1.5"/>'
                         f'<circle cx="257" cy="{y(new):.4f}" r="3.2" fill="{tone}"/></g>')
        return f"""<div class="marsgroup">
<h4 style="color:{tone}">{title} <span>· {len(selection)} passes</span></h4>
<svg viewBox="0 0 310 250" role="img" aria-label="{title}. All {len(selection)} distance errors moved closer to zero.">
<g font-size="14" text-anchor="middle">
<text x="75" y="15" fill="var(--muted)">Sphere</text>
<text x="257" y="15" fill="var(--muted)">With J₂</text>
{''.join(ticks)}{''.join(paths)}
<text x="171" y="241" fill="var(--muted)">Signed distance error (km)</text>
</g></svg></div>"""
    return f"""<figure class="mars">
<figcaption><b>Figure 10</b> &nbsp; The two passes through the same pull</figcaption>
<div class="marsgrid">
{group("rising pull","Increasing pull","var(--sea)")}
{group("falling pull","Decreasing pull","var(--rust)")}
</div>
<p class="fine">Each line compares two estimates at the same crossing. Above zero the estimate is too far from Mars’s centre. Below zero it is too near. J₂ accounts for the leading departure from spherical gravity. Closely spaced lines overlap.</p>
</figure>"""


def breath(curve):
    def panel(side, title, colour):
        data = [r for r in curve if r["side"]==side]
        frac = float(data[0]["ridge_time"])
        cx=30+230*frac
        def coords(seq):
            return " ".join(f"{30+230*t:.2f},{164-y*68:.2f}" for t,y in seq)
        profile=coords((float(r["fraction"]),float(r["midpoint"])) for r in data)
        points=[(float(r["fraction"]),float(r["lower"])) for r in data]
        points += [(float(r["fraction"]),float(r["upper"])) for r in data[::-1]]
        sign = 1 if side=="rise" else -1
        reference=coords((k/100,1-sign*cos(k*pi/100)) for k in range(101))
        return f"""<div class="breathside">
<h4>{title}</h4>
<svg viewBox="0 0 280 211" role="img" aria-label="{title}. The median time to cross 1 was {frac:.1%} of the completed movement.">
<g fill="var(--muted)" font-size="12" text-anchor="middle">
<text x="12" y="32">2</text><text x="12" y="100">1</text><text x="12" y="168">0</text>
<text x="30" y="184">0%</text><text x="145" y="184">50%</text><text x="256" y="184">100%</text>
<text x="145" y="206">Share of elapsed time</text></g>
<path d="M30 28H260M30 96H260M30 164H260M145 28V164" fill="none" stroke="var(--rule)"/>
<polygon points="{coords(points)}" fill="{colour}" fill-opacity=".13"/>
<polyline points="{reference}" stroke="var(--muted)" stroke-dasharray="4 3" stroke-width="1.5" fill="none"/>
<polyline points="{profile}" stroke="{colour}" stroke-width="2.5" fill="none"/>
<path d="M{cx:.3f} 28V164" fill="none" stroke="{colour}" stroke-dasharray="2 2"/>
<circle cx="{cx:.3f}" cy="96" r="4.3" fill="{colour}" stroke="white" stroke-width="1.2"/>
<text x="{cx:.3f}" y="17" font-weight="600" font-size="15" text-anchor="middle" fill="{colour}">{frac:.1%}</text>
</svg></div>"""
    return f"""<figure class="breath">
<figcaption><b>Figure 8</b> &nbsp; Same height, different timing</figcaption>
<div class="breathgrid">{panel("rise","Rising signal","var(--sea)")}{panel("fall","Falling signal","var(--rust)")}</div>
<p class="fine">Solid curves show the median of 20 individual median profiles. Shading spans the middle half of those profiles. Dashes show a constant-speed circular reference. Dots mark median first crossing times, calculated separately from the curves. Each completed rise or fall is scaled to its own extremes.</p>
</figure>"""

