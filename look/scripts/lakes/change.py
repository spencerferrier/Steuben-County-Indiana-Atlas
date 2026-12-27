"""Where the lakes changed: evidence/lakes/change.json, and one picture for each step (geo/cover-lakes-YEAR.webp) for the layer sandbox.
Nine lakes were lowered and one was raised. Each old shore comes from the survey plats of 1831 or the county atlas of 1880, and today's from USGS 3DHP.
Needs evidence/lakes/today-8m.png, which fetch.py makes."""
import json, os, sys, numpy as np, cv2, re
from PIL import Image
from scipy import ndimage as nd
from rasterio.features import shapes, rasterize
from rasterio.transform import from_origin
from shapely.geometry import shape, mapping, Polygon
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)) + '/../../'; T = from_origin(-16702.5, 13430.9, 8, 8); AC = 4046.86   # x east, and north as positive here; written out in the map's own frame, where z runs south
im = lambda p: np.array(Image.open(H + 'evidence/' + p)); now = im('lakes/today-8m.png') > 0; a31 = im('1831/lakes-8m.png') > 127; q = im('1880/lakes-and-plats-8m.png'); a80 = (q == 1) | (q == 3)
# name, a point on the lake (x, z), the map that shows its old shore, the year by which it had changed, and what happened
L = [('Cedar Lake', (8400, -11022), 1831, 1889, 'Drained by ditches. Most of it was gone by the summer of 1889.'),
     ('Center Lake', (-1115, -258), 1831, 1889, 'Drained by ditches. By the summer of 1889 it was nearly all meadow and tamarack swamp.'),
     ('Silver Lake', (-5436, 1628), 1831, 1889, 'Lowered about three feet by ditches before 1889.'),
     ('Loon Lake', (-4248, -730), 1831, 1889, 'Lowered by ditches before 1889.'),
     ('Hogback Lake', (-7264, 2425), 1831, 1904, 'Lowered when dredges dug out Pigeon Creek in 1903 and 1904. One later account gives it 307 acres before the digging.'),
     ('Long Lake', (-2233, 6897), 1880, 1904, 'Lowered when dredges dug out Pigeon Creek in 1903 and 1904. The plan was to drop it nine feet.'),
     ('Golden Lake', (-5241, 4690), 1880, 1904, 'Lowered when dredges dug out Pigeon Creek in 1903 and 1904. The plan was to drop it nine feet.'),
     ('Pigeon Lake', (4690, 422), 1880, 1904, 'Dropped about five feet when dredges dug out Pigeon Creek in 1903 and 1904.'),
     ('Pleasant Lake', (-747, 7919), 1831, 1904, 'Lowered, by local account. The dredge from Cedar Lake ended its work here in 1904.'),
     ('Hamilton Lake', (6300, 9900), 1831, 1837, 'Raised about nine feet by a mill dam in 1837. Once called Fish Lake.')]
def pick(m, at):
    l, _ = nd.label(m); c, r = int((at[0] + 16702.5) / 8), int((at[1] + 13430.9) / 8); w = l[r - 60:r + 60, c - 60:c + 60]; v = np.bincount(w[w > 0].ravel()); return l == v.argmax()
def poly(m, least=2500):   # smooth outlines, with the corners of the 8 m cells taken off
    f = cv2.GaussianBlur(cv2.resize(m.astype(np.float32), None, fx=2, fy=2, interpolation=cv2.INTER_LINEAR), (0, 0), 3) > .5; t = from_origin(-16702.5, 13430.9, 4, 4)
    g = unary_union([shape(s).simplify(3) for s, v in shapes(f.astype('u1'), f, transform=t) if v]).buffer(0); return [p for p in getattr(g, 'geoms', [g]) if p.area > least]
out = []; rings = lambda P: [[[[round(x), round(-y)] for x, y in r.coords] for r in (p.exterior, *p.interiors)] for p in P]
for name, at, src, year, story in L:
    old = pick(a31 if src == 1831 else a80, at); near = nd.binary_dilation(old, iterations=25); today = now & near
    if year == 1837: mine = pick(now, at); new = pick(a80, at) & mine; ch = nd.binary_opening(new & ~old, iterations=2); today = mine
    else: ch = nd.binary_opening(old & ~now, iterations=2); today = now & old if name in ('Cedar Lake', 'Center Lake') else pick(now, at)
    P = poly(ch); c = np.argwhere(old).mean(0); out.append(dict(name=name, from_map=src, by=year, change='gained' if year == 1837 else 'lost', then=round(old.sum() * 64 / AC), now=round(today.sum() * 64 / AC), acres=round(sum(p.area for p in P) / AC), at=[round(c[1] * 8 - 16702.5), round(c[0] * 8 - 13430.9)], story=story, area=rings(P), shore=rings(poly(old))))
    print(name, src, 'then', out[-1]['then'], 'now', out[-1]['now'], 'changed', out[-1]['acres'])
import os.path as op; had = json.load(open(H + 'evidence/lakes/change.json')).get('pigeon_creek') if op.exists(H + 'evidence/lakes/change.json') else None   # the creek line is kept between runs
print('lost', sum(o['acres'] for o in out if o['change'] == 'lost'), 'gained', sum(o['acres'] for o in out if o['change'] == 'gained')); json.dump(dict(pigeon_creek=had, source='US General Land Office, survey plats of 1831; county atlas of 1880; US Geological Survey, 3D Hydrography Program', lakes=out), open(H + 'evidence/lakes/change.json', 'w'), separators=(',', ':'))
S = json.load(open(H + 'sandbox-layers.json'))['cover'] if 'shrank' in open(H + 'sandbox-layers.json').read() else dict(shrank=dict(color='#d4722e'), grew=dict(color='#1d4e86')); rgb = lambda k: [int(S[k]['color'][i:i + 2], 16) for i in (1, 3, 5)]
for y in (1837, 1889, 1904):
    a = np.zeros((3293 * 2, 4096 * 2, 4), np.uint8); sx, sz = 8192 / (4175 * 8), 6586 / (3357 * 8)
    for o in out:
        if o['by'] > y: continue
        m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.round((np.array(r, float) - [-16702.5, -13430.9]) * [sx, sz]).astype(np.int32) for p in o['area'] for r in p], 1); a[m > 0] = [*rgb('grew' if o['change'] == 'gained' else 'shrank'), 225]
    b = a.astype(np.float32); b[..., :3] *= b[..., 3:] / 255; b = cv2.resize(b, (4096, 3293), interpolation=cv2.INTER_AREA); b[..., :3] /= np.maximum(b[..., 3:] / 255, 1 / 255); f = f'{H}geo/cover-lakes-{y}.webp'; Image.fromarray(b.clip(0, 255).astype(np.uint8), 'RGBA').save(f, quality=80, method=4); print(y, os.path.getsize(f) // 1024, 'KB')
