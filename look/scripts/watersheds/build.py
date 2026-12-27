"""Clip the watersheds to the county. Writes geo/watersheds.json: divides as lines, each drawn once, and a name for each watershed.
Run: python scripts/watersheds/build.py"""
import json, os
from shapely.geometry import shape, Polygon, Point
from shapely.affinity import affine_transform
from shapely.ops import linemerge, unary_union
from shapely.ops import polylabel
L = os.path.join(os.path.dirname(__file__), '../../'); CX, CY = 666524.92, 4612124.58
S = json.load(open(L + 'geo/story.json')); W = json.load(open(L + 'evidence/watersheds/wbd-huc10.json'))
county = unary_union([Polygon(t['edge']).buffer(12) for t in S['townships']]).buffer(-12); inner = county.buffer(-60)
NAME = {'West Branch Saint Joseph River': 'West Branch St. Joseph River', 'Nettle Creek-Saint Joseph River': 'Nettle Creek'}
G = {f['properties']['name']: affine_transform(shape(f['geometry']), [1, 0, 0, -1, -CX, CY]).buffer(0) for f in W['features']}
G = {NAME.get(k, k): g.intersection(county) for k, g in G.items()}; G = {k: g for k, g in G.items() if g.area > 1e5}
edge = unary_union([g.boundary.intersection(inner) for g in G.values()]); edge = linemerge(edge) if edge.geom_type != 'LineString' else edge
lines = [q.simplify(12) for q in getattr(edge, 'geoms', [edge]) if q.length > 40]
sheds = []
for k, g in sorted(G.items(), key=lambda q: -q[1].area):
    p = max(getattr(g, 'geoms', [g]), key=lambda q: q.area); c = polylabel(p.simplify(60), 80); inside = [t['name'] for t in S['towns'] if g.contains(Point(t['at']))]
    share = round(100 * g.area / county.area, 1); sheds.append(dict(name=k, share=share, **(dict(at=[round(c.x), round(c.y)]) if share >= 1 else {}))); print(k, sheds[-1]['share'], sheds[-1].get('at'), inside)
print('sum', round(sum(q['share'] for q in sheds), 1), 'county km2', round(county.area / 1e6, 1), 'lines', len(lines), sum(len(q.coords) for q in lines))
json.dump(dict(lines=[[[round(x), round(z)] for x, z in q.coords] for q in lines], sheds=sheds), open(L + 'geo/watersheds.json', 'w'), separators=(',', ':'))
