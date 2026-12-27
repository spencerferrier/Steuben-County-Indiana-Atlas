"""The plate "Where the Water Moved": one drawing, written as a page that zooms (OUT/where-the-water-moved.html). print.cjs turns the same page into a 24 by 18 inch PDF.
Run: python scripts/lakes/plate.py HEIGHTS.npy OUT   HEIGHTS is USGS 3DEP 1/3 arc-second elevation on the 8 m frame in HANDOFF.md."""
import base64, io, json, os, sys, html, numpy as np, cv2
from PIL import Image
from rasterio.features import shapes
from rasterio.transform import from_origin
from shapely.geometry import shape
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)) + '/../../'; Z, OUT = np.load(sys.argv[1]).astype(np.float32), sys.argv[2]; os.makedirs(OUT, exist_ok=True)
J = lambda p: json.load(open(H + p)); G, S, C = J('geo/county.json'), J('geo/story.json'), J('evidence/lakes/change.json'); X0, Z0, W, D = -16702.5, -13430.9, 4175 * 8, 3357 * 8; b64 = lambda b: base64.b64encode(b).decode()
INK, INK2, RED, PAPER, WATER, SHRANK, GREW = '#2B2620', '#5d5245', '#A23B2A', '#F6F1E3', '#6E9FBA', '#d4722e', '#1d4e86'
# ---------- the ground: relief from three sides, with the muck of 1933 ----------
z = cv2.GaussianBlur(Z, (0, 0), 1.8); gy, gx = np.gradient(z, 8.); n = np.sqrt((gx * 3) ** 2 + (gy * 3) ** 2 + 1); sh = sum(w * np.clip((-gx * 3 * np.sin(np.radians(a)) + gy * 3 * np.cos(np.radians(a))) * .72 + .69, 0, None) / n for a, w in ((315, .55), (270, .2), (0, .25)))
tint = np.interp(cv2.GaussianBlur(Z, (0, 0), 20), [270, 300, 340], [0, .5, 1])[..., None]; base = np.array([238, 230, 206]) * (1 - tint) + np.array([228, 214, 184]) * tint; muck = cv2.GaussianBlur((np.array(Image.open(H + 'evidence/1933/muck-8m.png')) > 127).astype(np.float32), (0, 0), 1.2)[..., None]
c = (base * (1 - muck * .62) + np.array([176, 180, 138]) * muck * .62) * (np.clip(sh / .69, .55, 1.3)[..., None] * .7 + .3); buf = io.BytesIO(); Image.fromarray(c.clip(0, 255).astype(np.uint8)).save(buf, 'JPEG', quality=80, optimize=True); print('ground', len(buf.getvalue()) // 1024, 'KB')
# ---------- shapes ----------
t8 = np.array(Image.open(H + 'evidence/lakes/today-8m.png')) > 0; f = cv2.GaussianBlur(cv2.resize(t8.astype(np.float32), None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR), (0, 0), 1.6) > .5
wat = unary_union([shape(s).simplify(2.5) for s, v in shapes(f.astype('u1'), f, transform=from_origin(X0, -Z0, 4, 4)) if v]).buffer(0); ring = lambda r: 'M' + 'L'.join(f'{round(x)} {round(y)}' for x, y in r[:-1]) + 'Z'
water = ''.join(ring([(x, -y) for x, y in r.coords]) for p in wat.geoms if p.area > 1500 for r in (p.exterior, *p.interiors)); area = lambda o, k: ''.join(ring(r) for p in o[k] for r in p); line = lambda L: ''.join('M' + 'L'.join(f'{round(x)} {round(y)}' for x, y in l) for l in L)
esc = html.escape; T = lambda x, y, s, z=20, f='p', w=400, a='start', c=INK, e='': f'<text x="{x:g}" y="{y:g}" font-size="{z:g}" class="{f}" font-weight="{w}" text-anchor="{a}" fill="{c}" {e}>{esc(s)}</text>'
from PIL import ImageFont
from fontTools.ttLib import TTFont
_f = TTFont(H + 'node_modules/@fontsource/source-serif-4/files/source-serif-4-latin-400-normal.woff'); _c, _w, _u = _f.getBestCmap(), _f['hmtx'], _f['head'].unitsPerEm; wide_of = lambda s, z: sum(_w[_c.get(ord(q), 'space')][0] for q in s) / _u * z
def para(x, y, s, wide, z=20, lead=1.36, f='s', c=INK, per=.445):
    out, l = [], ''; 
    for q in s.split():
        if wide_of(l + ' ' + q, z) > wide and l: out.append(l); l = q
        else: l = (l + ' ' + q).strip()
    out.append(l); return ''.join(T(x, y + i * z * lead, q, z, f, c=c) for i, q in enumerate(out)), y + len(out) * z * lead
# ---------- the sheet, 100 units to the inch ----------
PW, PH = 2400, 1800; o = []
TURN = 1.33; ct, st = np.cos(np.radians(TURN)), np.sin(np.radians(TURN))   # the map's grid leans 1.33 degrees from true north here, so the land is turned back by that much
tn = lambda x, zz: (x * ct - zz * st, x * st + zz * ct); B = np.array([tn(*q) for q in G['outline']]); lo, hi = B.min(0), B.max(0); PX0, PX1, PY0 = 64, 1560, 226; k = 1440 / (hi[0] - lo[0]); MH = (hi[1] - lo[1]) * k; ox, oy = (PX0 + PX1) / 2 - (lo[0] + hi[0]) / 2 * k, PY0 - lo[1] * k; MX, MY, MW = (PX0 + PX1) / 2 - 720, PY0, 1440
P = lambda x, zz: (ox + tn(x, zz)[0] * k, oy + tn(x, zz)[1] * k)
o.append(f'<rect width="{PW}" height="{PH}" fill="{PAPER}"/><rect x="24" y="24" width="{PW - 48}" height="{PH - 48}" fill="none" stroke="{INK}" stroke-width="3"/><rect x="33" y="33" width="{PW - 66}" height="{PH - 66}" fill="none" stroke="{INK}" stroke-width="1"/>')
lost, got = (sum(q['acres'] for q in C['lakes'] if q['change'] == w) for w in ('lost', 'gained')); r5 = lambda v: f'{round(v / 5) * 5:,}'
o.append(T(62, 118, 'Where the Water Moved', 78, 'a') + T(64, 166, 'Lakes lowered and lakes raised in Steuben County, Indiana, from the survey of 1831 to today', 31, 's', c=INK2) + f'<rect x="64" y="188" width="150" height="6" fill="{RED}"/>')
o.append(f'<g id="land"><g transform="translate({ox:.3f} {oy:.3f}) rotate({TURN}) scale({k:.6f})"><g clip-path="url(#county)"><use href="#ground"/><path d="{line(G["creek"])}" class="cr"/><path d="{line(C["pigeon_creek"])}" class="pc0"/><path d="{line(C["pigeon_creek"])}" class="pc"/><use href="#water"/><use href="#change"/></g><path d="{line([G["outline"] + G["outline"][:1]])}" fill="none" stroke="{INK}" stroke-width="{3.2 / k:.1f}" stroke-linejoin="round"/></g>')
lab = lambda x, zz, s, z=19, dx=0, dy=0, a='middle', f='p', w=600, c=INK: T(P(x, zz)[0] + dx, P(x, zz)[1] + dy, s, z, f, w, a, c, 'class2="h"').replace('class="' + f + '"', f'class="{f} h"').replace(' class2="h"', '')
for n, x, zz, dx, dy in (('Lake James', -3529, -7549, 34, -6), ('Clear Lake', 12915, -10924, 0, 8), ('Crooked Lake', -6053, -4040, -70, 6), ('Lake Gage', -9670, -6347, 0, 8), ('Fox Lake', -2083, 1886, 10, 30), ('Big Turkey Lake', -15538, 6794, 70, 22), ('Lake Pleasant', -7347, -12210, -36, 44)): o.append(lab(x, zz, n, 15.5, dx, dy, f='i', w=400, c='#24485a'))
OFF = {'Cedar Lake': (7250, -11750, 0, 0, 'end'), 'Center Lake': (150, -800, 0, 0, 'start'), 'Silver Lake': (-4150, 850, 0, 0, 'start'), 'Loon Lake': (-4250, -1950, 0, 0, 'middle'), 'Hogback Lake': (-8400, 3500, 0, 0, 'end'), 'Long Lake': (-3300, 8000, 0, 0, 'end'), 'Golden Lake': (-6500, 5700, 0, 0, 'end'), 'Pigeon Lake': (6350, 800, 0, 0, 'start'), 'Hamilton Lake': (8300, 9300, 0, 0, 'start'), 'Pleasant Lake': (300, 8350, 0, 0, 'start')}
for q in C['lakes']: x, zz, dx, dy, a = OFF[q['name']]; o.append(lab(x, zz, q['name'], 24, dx, dy, a, 'p', 600) + lab(x, zz, f"about {r5(q['then'])} acres, now {r5(q['now'])}", 16.5, dx, dy + 21, a, 'p', 400))
for t in S['towns']:
    if t['id'] in ('angola', 'fremont', 'hamilton', 'orland', 'hudson', 'ashley', 'metz') or t['name'] == 'Flint':
        (x, y), left = P(*t['at']), t['id'] in ('hudson',); big = t['id'] in ('angola',); o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6 if big else 4.5}" fill="{PAPER}" stroke="{INK}" stroke-width="2.2"/>' + T(x + (-10 if left else 11), y + 6, t['name'], 20 if big else 17, 'p h', 600 if big else 400, 'end' if left else 'start'))
ALSO = [('Lake George', -864, -12100, 1, 'raised about 4 feet, 1836'), ('Ball Lake', 4780, 11611, 0, 'lowered about 4 feet, 1890'), ('Barton Lake', -5387, -12006, 0, 'lowered about 8 feet, 1896'), ('Failing Lakes', -60, -6865, 0, 'one lake once, drained to six'), ('Tamarack Lake', -10621, -9306, 0, 'lowered before 1889'), ('Bower Lakes', -3097, 5882, 0, 'six feet planned, 1902')]
tri = lambda x, y, up, s=11: f'<path d="M{x - s:.1f} {y + (s if up else -s) * .8:.1f}h{2 * s}l{-s} {(-1 if up else 1) * s * 1.7:.1f}z" fill="{GREW if up else SHRANK}" stroke="{PAPER}" stroke-width="2.5" paint-order="stroke"/>'
AT = {'Barton Lake': (18, 2, 'start'), 'Lake George': (16, 30, 'start'), 'Ball Lake': (0, 30, 'middle'), 'Failing Lakes': (18, 2, 'start'), 'Tamarack Lake': (18, 2, 'start'), 'Bower Lakes': (18, -6, 'start')}
for n, x, zz, up, tx in ALSO: (a_, b_), (dx, dy, an) = P(x, zz), AT[n]; o.append(tri(a_, b_, up) + T(a_ + dx, b_ + dy, n, 18, 'p h', 600, an) + T(a_ + dx, b_ + dy + 17, tx, 14, 'p h', 400, an))
o.append(T(*P(-13000, 700), 'Pigeon Creek', 17, 'i h', c='#8a3a12') + '</g>')
# scale bar and north
mi = 1609.344 * k; sx, sy = (PX0 + PX1) / 2 - 3.2 * mi, MY + MH + 30; o.append(''.join(f'<rect x="{sx + i * mi:.1f}" y="{sy}" width="{mi:.1f}" height="8" fill="{INK if i % 2 == 0 else PAPER}" stroke="{INK}" stroke-width="1.4"/>' for i in range(4)) + ''.join(T(sx + i * mi, sy + 28, str(i) + (' miles' if i == 4 else ''), 16, a='start' if i == 4 else 'middle') for i in (0, 2, 4)) + f'<path d="M{sx + 5.6 * mi:.0f} {sy + 24}v-40m-8 12l8 -14l8 14" fill="none" stroke="{INK}" stroke-width="2.6"/>' + T(sx + 5.6 * mi + 16, sy + 8, 'North', 16))
# ---------- close views, all at one scale ----------
IX, IW, IH, GAP, IY, VIEW, ROW = 1610, 236, 206, 15, 96, 4000, 341; ki = IW / VIEW; o.append(T(IX, 72, 'Ten lakes at one scale', 30, 'a') + T(IX + 730, 72, 'Each view is about 2.5 miles across', 17, c=INK2, a='end'))
order = ['Hamilton Lake', 'Cedar Lake', 'Center Lake', 'Silver Lake', 'Loon Lake', 'Hogback Lake', 'Long Lake', 'Golden Lake', 'Pigeon Lake', 'Pleasant Lake']; by = {q['name']: q for q in C['lakes']}; spots = {}
for i, name in enumerate(order):
    q = by[name]; x, y = IX + i % 3 * (IW + GAP), IY + i // 3 * ROW; pts = np.array([p for g in q['shore'] + q['area'] for p in g[0]]); m = (pts.min(0) + pts.max(0)) / 2; spots[name] = [round(float(v)) for v in m]
    o.append(f'<g class="close" data-lake="{name}"><clipPath id="v{i}"><rect x="{x}" y="{y}" width="{IW}" height="{IH}"/></clipPath><g clip-path="url(#v{i})"><g transform="translate({x + IW / 2 - tn(*m)[0] * ki:.2f} {y + IH / 2 - tn(*m)[1] * ki:.2f}) rotate({TURN}) scale({ki:.6f})"><use href="#ground"/><use href="#water"/><use href="#change"/><path d="{area(q, "shore")}" fill="none" stroke="{INK}" stroke-width="22" stroke-dasharray="80 50"/></g></g><rect x="{x}" y="{y}" width="{IW}" height="{IH}" fill="none" stroke="{INK}" stroke-width="2"/>')
    o.append(T(x, y + IH + 26, name, 23, w=600) + T(x, y + IH + 47, f"About {r5(q['then'])} acres in {q['from_map']}, now {r5(q['now'])}", 16.5) + para(x, y + IH + 66, q['story'], IW, 14.8, 1.22, 's', INK2)[0] + '</g>')
# ---------- how it happened, the key, and the sources ----------
BY = MY + MH + 118; cw = 470
for i, (yr, hd, tx) in enumerate((('1837', 'A dam', f'A mill dam raises Hamilton Lake, then called Fish Lake, by about nine feet. The lake takes in about {r5(got)} acres of low ground.'), ('By 1889', 'Ditches', 'Ditches draw the water down. Cedar and Center Lakes are nearly gone by the summer of 1889, and Silver and Loon Lakes stand lower.'), ('1903 to 1904', 'Dredges', 'Two steam dredges dig out Pigeon Creek from near Cedar Lake to the west side of the county. Pigeon, Pleasant, Long, Golden, and Hogback Lakes fall.'))):
    x = 64 + i * (cw + 26); o.append(f'<rect x="{x}" y="{BY - 26}" width="{cw}" height="3" fill="{INK}"/>' + T(x, BY + 16, yr, 36, 'a', c=RED) + para(x, BY + 52, tx, cw, 23, 1.36)[0])
KX, KY = IX + IW + GAP + 6, IY + 3 * ROW + 2; 
for i, (kind, tx) in enumerate(((SHRANK, 'Lake before, land or marsh today'), (GREW, 'Land before, lake today'), (WATER, 'Lake today'), ('dash', 'Shore on the old map'), ('creek', 'Pigeon Creek, dug out by the dredges'), ('down', 'Also lowered, old shore not drawn'), ('up', 'Also raised, old shore not drawn'), ('#b9bb92', 'Muck and peat on the soil map of 1933'))):
    x, y = KX, KY + i * 32; o.append((tri(x + 19, y + 11, kind == 'up') if kind in ('down', 'up') else f'<path d="M{x} {y + 10}h38" stroke="{INK}" stroke-width="2.4" stroke-dasharray="7 4"/>' if kind == 'dash' else f'<path d="M{x} {y + 10}h38" stroke="{PAPER}" stroke-width="7"/><path d="M{x} {y + 10}h38" stroke="#8a3a12" stroke-width="4"/>' if kind == 'creek' else f'<rect x="{x}" y="{y}" width="38" height="20" fill="{kind}" stroke="{INK}" stroke-width="1"/>') + T(x + 48, y + 16, tx, 17.5))
a, y = para(IX, IY + 4 * ROW + 24, f'In all, about {round(lost / 50) * 50:,} acres of lake became land or marsh. The surveyors of 1831 measured where their lines crossed a shore and sketched the rest, so the old shapes and acres are rough. Pleasant Lake is marked from local knowledge, and the others from written accounts.', 735, 20, 1.36); o.append(a)
a, y = para(IX, y + 16, 'Sources. US General Land Office, survey plats of 1831. County atlas of 1880. Charles R. Dryer, “Report Upon the Geology of Steuben County,” 1889. Harvey W. Morley, ed., The 1955 History. Pete Hippensteel, “Dredging at Turn of 20th Century Reshaped Steuben Landscape,” KPC News. J. I. Perrey and D. M. Corbett, Hydrology of Indiana Lakes, 1956. Soil map of 1933. Today’s lakes, streams, and ground heights, US Geological Survey.', 735, 15.5, 1.34, 's', INK2); o.append(a); o.append(T(IX, 1738, 'Created by Spencer Ferrier', 18, w=600))
defs = f'<defs><clipPath id="county"><path d="{line([G["outline"]])}Z"/></clipPath><image id="ground" x="{X0}" y="{Z0}" width="{W}" height="{D}" preserveAspectRatio="none" href="data:image/jpeg;base64,{b64(buf.getvalue())}"/><path id="water" d="{water}" fill="{WATER}" stroke="#4b7f9c" stroke-width="9"/><g id="change" fill-rule="evenodd"><path d="{"".join(area(q, "area") for q in C["lakes"] if q["change"] == "lost")}" fill="{SHRANK}"/><path d="{"".join(area(q, "area") for q in C["lakes"] if q["change"] == "gained")}" fill="{GREW}"/></g></defs>'
FN = H + 'node_modules/@fontsource/'; face = lambda n, p, w=400, s='normal': f"@font-face{{font-family:'{n}';font-weight:{w};font-style:{s};src:url(data:font/woff2;base64,{b64(open(FN + p, 'rb').read())})}}"; px, sf = 'ibm-plex-sans-condensed/files/ibm-plex-sans-condensed-latin-', 'source-serif-4/files/source-serif-4-latin-400-'
fonts = face('Slab', 'alfa-slab-one/files/alfa-slab-one-latin-400-normal.woff2') + face('Plex', px + '400-normal.woff2') + face('Plex', px + '600-normal.woff2', 600) + face('Serif4', sf + 'normal.woff2') + face('Serif4', sf + 'italic.woff2', 400, 'italic')
svg = f'<svg id="plate" viewBox="0 0 {PW} {PH}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Map of Steuben County, Indiana, showing nine lakes that shrank and one that grew">{defs}{"".join(o)}</svg>'
data = dict(size=[PW, PH], map=[MX, round(MY), MW, round(MH)], lakes=[dict(name=n, at=[round(v, 1) for v in P(*spots[n])], w=round(4600 * k), then=r5(by[n]['then']), year=by[n]['from_map'], now=r5(by[n]['now']), story=by[n]['story']) for n in order])
open(OUT + '/where-the-water-moved.html', 'w').write(open(H + 'scripts/lakes/plate.html').read().replace('/*FONTS*/', fonts).replace('<!--PLATE-->', svg).replace('/*DATA*/', json.dumps(data, ensure_ascii=False))); print('page', os.path.getsize(OUT + '/where-the-water-moved.html') // 1024, 'KB')
