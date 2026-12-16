"""Build/validate an offline reading map from published repository records only.

No experiment, target archive, prediction CSV or protected anchor is opened.
"""
from pathlib import Path
import hashlib
import json
import math
import sys

from prime_chart_content import META, SOURCES, NODES, EDGES, ROUTES, HISTORY, EXAMPLES, HIERARCHY

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def assemble():
    sources = {}
    for key, item in SOURCES.items():
        path = ROOT / item['path']
        raw = path.read_bytes()
        lines = raw.decode('utf-8-sig').splitlines()
        hits = [i for i, line in enumerate(lines) if item['anchor'] in line]
        assert hits, f"Missing source anchor: {key} / {item['anchor']}"
        start = hits[0]
        sources[key] = {**item, 'sha256': hashlib.sha256(raw).hexdigest(),
                        'line': start + 1, 'excerpt': '\n'.join(lines[start:start+65]),
                        'href': '../../' + item['path']}
    ids = [n['id'] for n in NODES]
    assert len(ids) == len(set(ids))
    edgeids = [e['id'] for e in EDGES]
    assert len(edgeids) == len(set(edgeids))
    for node in NODES:
        assert node['status'] in {'exact', 'observed', 'mixed', 'open'}
        for field in ['identity','cut','orientation','operator','meaning','origin','evidence','limit']:
            assert node[field], (node['id'], field)
    for edge in EDGES:
        assert edge['a'] in ids and edge['b'] in ids
        assert edge['kind'] in {'exact','observed','interpretation','hypothesis'}
    for item in [*NODES, *EDGES, *HISTORY, *EXAMPLES.values()]:
        assert item['refs'] and set(item['refs']) <= set(sources)
    for route in ROUTES:
        assert set(route['nodes']) <= set(ids)
    for event in HISTORY:
        assert event['node'] in ids
    by_id = {n['id']:n for n in NODES}
    for relation in HIERARCHY:
        assert by_id[relation['parent']]['world']['y'] > by_id[relation['child']]['world']['y']
        assert set(relation['refs']) <= set(sources)
    for a,b in [('integer','field'),('integer','childmean'),('gate','transport'),('gap','contact'),('locator','upper')]:
        assert by_id[a]['world']['y'] == by_id[b]['world']['y'], f'View changed scale: {a}/{b}'
    # Check only the small already-published examples, not new prime targets.
    assert [r['a'] + r['b'] for r in EXAMPLES['pairs']['rows']] == [2,2,2]
    alignment = EXAMPLES['alignment']
    assert math.lcm(*alignment['gates']) == alignment['N']
    assert all(a*b == alignment['N'] for a,b in zip(alignment['gates'], alignment['partners']))
    return dict(meta=META, sources=sources, nodes=NODES, edges=EDGES, routes=ROUTES,
                history=HISTORY, examples=EXAMPLES, hierarchy=HIERARCHY)

def main():
    data = assemble()
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    template = (HERE/'prime_star_chart.template.html').read_text(encoding='utf-8')
    assert template.count('/*__ATLAS_DATA__*/null') == 1
    html = template.replace('/*__ATLAS_DATA__*/null', payload.replace('<','\\u003c'))
    assert html.count('/*__SCENE3D__*/') == 1
    html = html.replace('/*__SCENE3D__*/', (HERE/'prime_scene3d.js').read_text(encoding='utf-8'))
    (HERE/'prime_star_chart.json').write_text(payload+'\n', encoding='utf-8')
    (HERE/'prime_star_chart.html').write_text(html, encoding='utf-8')
    manifest = {k: {p:v for p,v in s.items() if p != 'excerpt'} for k,s in data['sources'].items()}
    (HERE/'source_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    report = {'status':'PASS', 'scope':'Artifact integrity and published small examples only; no scientific retest',
              'nodes':len(NODES),'relations':len(EDGES),'sources':len(SOURCES),'routes':len(ROUTES),
              'checks':['Source files and anchors exist','SHA-256 source fingerprints recorded',
                        'Unique node and edge IDs','All relationships have valid endpoints and source references',
                        'All nodes declare identity, cut, orientation, evidence and boundary',
                        'All navigation routes and history pointers resolve',
                        'PN23 published pairs retain exact total 2','510 published LCM and partner products agree',
                        'All declared child heights lie below their parents in world space',
                        'Alternative views retain the same declared world-space height'],
              'html_bytes':(HERE/'prime_star_chart.html').stat().st_size}
    (HERE/'validation.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__ == '__main__':
    main()
