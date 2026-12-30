"""Makes ride/data from the county map and the Census Bureau's rail file.

Run from anywhere: python3 ride/tools/build_data.py            every ride, side by side
                   python3 ride/tools/build_data.py wabash-1944   one ride
"""
import json, math, random, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
RIDE = Path(__file__).resolve().parents[1]; ROOT = RIDE.parent; GEO = ROOT / 'docs/geo'; OUT = RIDE / 'data'
g = json.load(open(GEO / 'county.json')); f = g['frame']; MI = 1609.344; rnd = random.Random(1909)
KEYS = ['jackson-1909', 'valley-1916', 'lake-james-1913', 'wabash-1944']

def index():  # the small map on the first screen
    lines = {}; stops = {}
    for k in KEYS:
        d = json.load(open(OUT / f'{k}.json')); r = d['route']; m = d['stops']; a, b = (int(v * MI / d['step']) for v in (m[0], m[-1])); lines[k] = [round(v) for i in sorted({*range(a, b, 10), b}) for v in r[i * 2:i * 2 + 2]]
        names = [q['name'] for q in json.load(open(RIDE / f'rides/{k}.json'))['stops']]; stops[k] = [[n, *(round(v) for v in r[int(q * MI / d['step']) * 2:][:2])] for n, q in zip(names, m)]
    json.dump({'frame': {k: f[k] for k in ('x0', 'z0', 'w', 'd')}, 'outline': [round(v) for q in g['outline'] for v in q], 'lines': lines, 'stops': stops}, open(OUT / 'lines.json', 'w'), separators=(',', ':'))
    Image.open(OUT / 'ground-1910.jpg').resize((1800, 1447), Image.LANCZOS).save(OUT / 'map.jpg', quality=78, optimize=True)
if len(sys.argv) < 2:
    runs = [subprocess.Popen([sys.executable, __file__, k]) for k in KEYS]; bad = [r.wait() for r in runs]
    if any(bad): sys.exit(1)
    index(); sys.exit()
KEY = sys.argv[1]; MAIN, YEAR = KEY.rsplit('-', 1)[0], int(KEY[-4:]); C = json.load(open(RIDE / f'rides/{KEY}.json')); STREET = MAIN == 'lake-james'

def loc(lon, lat):  # longitude and latitude to the county map's meters (UTM zone 16)
    a = 6378137; fl = 1 / 298.257222101; e2 = fl * (2 - fl); ep = e2 / (1 - e2); k = .9996; p = math.radians(lat); l = math.radians(lon + 87)
    N = a / math.sqrt(1 - e2 * math.sin(p) ** 2); T = math.tan(p) ** 2; C = ep * math.cos(p) ** 2; A = l * math.cos(p)
    M = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * p) + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * p) - (35 * e2 ** 3 / 3072) * math.sin(6 * p))
    x = k * N * (A + (1 - T + C) * A ** 3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * ep) * A ** 5 / 120) + 500000
    y = k * (M + N * math.tan(p) * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A ** 4 / 24 + (61 - 58 * T + T * T + 600 * C - 330 * ep) * A ** 6 / 720))
    return x - f['cx'], -(y - f['cy'])

# --- the Fort Wayne to Jackson line, joined end to end from Ray south
S = [[loc(*q) for q in p] for _, p in json.load(open(RIDE / 'tools/census-rail-2023.json'))]
start = loc(-84.8692, 41.7599); end = loc(-85.0191, 41.5315); route = [start]; left = S[:]
while math.dist(route[-1], end) > 40 and left:
    c = [(math.dist(q[0], route[-1]), -sum(math.dist(a, b) for a, b in zip(q, q[1:])), q, p) for p in left for q in (p, p[::-1]) if q[-1][1] > q[0][1]]
    c.sort(key=lambda v: (v[0] > 3, round(v[0]) if v[0] > 3 else 0, v[1])); d, _, q, p = c[0]
    if d > 3: print('joined a gap of', round(d), 'm at', [round(v) for v in route[-1]])
    if d > 700: break
    left.remove(p); route += q
north = next(p for p in S if math.dist(p[-1], start) < 5 and p[0][0] > start[0] + 1000)  # a little of the Michigan side, so the train has track behind it
route = [p for p in north if p[1] > f['z0'] + 6] + route[1:]
route = [p for p in route if p[1] < 12320] + [(-1440, 12400), (-1437.8, 12489.3), (-1425.1, 12931.1)]  # today's track curves onto the Wabash. The old line went straight across it
jackson = route
line = lambda o: o['line'] if isinstance(o, dict) else o
def chain(pieces):  # the traced pieces of one line, end to end
    P = []
    for v in pieces:
        for q in line(v):
            if not P or math.dist(q, P[-1]) > 12 and (MAIN == 'lake-james' or q[0] > P[-1][0]): P.append(list(q))
    return P
def resample(P, step):
    d = [0]
    for a, b in zip(P, P[1:]): d.append(d[-1] + math.dist(a, b))
    n = max(1, round(d[-1] / step)); s = np.linspace(0, d[-1], n + 1); A = np.array(P); return np.c_[np.interp(s, d, A[:, 0]), np.interp(s, d, A[:, 1])], d[-1]
def cross(A, B):
    for a, b in zip(A, A[1:]):
        for c, e in zip(B, B[1:]):
            D = (b[0] - a[0]) * (e[1] - c[1]) - (b[1] - a[1]) * (e[0] - c[0])
            if abs(D) < 1e-9: continue
            t = ((c[0] - a[0]) * (e[1] - c[1]) - (c[1] - a[1]) * (e[0] - c[0])) / D; u = ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / D
            if 0 <= t <= 1 and 0 <= u <= 1: return [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])], math.atan2(e[1] - c[1], e[0] - c[0])
valley = []; vx = None
if YEAR < 1918:  # opened to Angola in 1907, to Berlien in 1913, past North Metz in 1914 and 1915
    for v in g['valley']:
        for q in line(v):
            if not valley or q[0] > valley[-1][0] + 5: valley.append(list(q))
    vx = cross(resample(jackson, 25)[0].tolist(), valley); (vx_, vz_), vd = vx; c, w = math.cos(vd), math.sin(vd)
    away = [q for q in valley if abs((q[0] - vx_) * c + (q[1] - vz_) * w) > 135]  # straight where it dips under the Jackson line
    k = next(i for i, q in enumerate(away) if q[0] > vx_); valley = away[:k] + [[vx_ + c * a, vz_ + w * a] for a in range(-130, 131, 20)] + away[k:]
route = {'jackson': jackson, 'valley': valley, 'wabash': [q for v in g['wabash'] for q in line(v)], 'lake-james': [q for v in g['electric'] for q in line(v)]}[MAIN]
R, L = resample(route, 25)
for _ in range(2 if STREET else 6): R[1:-1] = R[:-2] * .25 + R[1:-1] * .5 + R[2:] * .25
R, L = resample(R.tolist(), 25); cum = np.arange(len(R)) * L / (len(R) - 1)
def near(x, z): d = np.hypot(R[:, 0] - x, R[:, 1] - z); i = int(d.argmin()); return cum[i], float(d[i])

# --- ground, with the bed smoothed so the track has a railroad's gentle grade
d = g['dem']; nx, nz = d['nx'], d['nz']; Z = np.array(d['z'], float).reshape(nz, nx) / 10 + (0 if max(d['z']) > 2000 else d['min'])
def hgt(H, x, z):
    u = min(max((x - f['x0']) / f['w'] * (nx - 1), 0), nx - 1.001); v = min(max((z - f['z0']) / f['d'] * (nz - 1), 0), nz - 1.001); i, j = int(u), int(v); a, b = u - i, v - j
    return (H[j, i] * (1 - a) + H[j, i + 1] * a) * (1 - b) + (H[j + 1, i] * (1 - a) + H[j + 1, i + 1] * a) * b
prof = np.array([hgt(Z, *p) for p in R]); k = np.exp(-np.linspace(-2, 2, 45) ** 2); k /= k.sum(); prof = np.convolve(np.pad(prof, 22, 'edge'), k, 'valid')
cw, cd = f['w'] / (nx - 1), f['d'] / (nz - 1)
for j in range(nz):
    z = f['z0'] + j * cd
    for i in range(nx):
        x = f['x0'] + i * cw; q = np.hypot(R[:, 0] - x, R[:, 1] - z); m = int(q.argmin())
        if q[m] < 230: t = min(1, max(0, (q[m] - 70) / 160)); t = t * t * (3 - 2 * t); Z[j, i] = prof[m] * (1 - t) + Z[j, i] * t

RL = R.tolist(); stops = []
for q in C['stops']:  # a stop is given by its mile on the line, by a place, or by miles after another stop
    if 'mile' in q: m = q['mile']
    elif 'lonlat' in q: m = near(*loc(*q['lonlat']))[0] / MI
    elif 'at' in q: m = near(*q['at'])[0] / MI
    else: m = stops[-1] + q['after']
    stops.append(round(m + q.get('shift', 0), 3))
print(KEY, 'miles', round(L / MI, 2), 'stops', dict(zip([q['name'] for q in C['stops']], stops)), 'under' if vx else '')
for n, o in (('Jackson line', jackson), ('Valley Line', valley), ('Wabash', line(g['wabash'][0])), ('electric cars', [q for v in g['electric'] for q in line(v)])):
    x = cross(RL, o) if o and n.split()[0].lower() != MAIN and not (STREET and n == 'electric cars') else None
    if x: print('   crosses', n, 'at mile', round(near(*x[0])[0] / MI, 2))
for t in g['towns']:
    s, o = near(*t['at'])
    if o < 2600: print('  ', KEY, t['name'], 'mile', round(s / MI, 2), 'off', round(o), 'm')

# --- roads of the 1880 atlas, houses, trees
lim = lambda x, z, m=2600: near(x, z)[1] < m
roads = [[[round(a) for a in p] for p in line(r)] for r in g['road40' if YEAR > 1935 else 'road80']]
roads_near = [r for r in roads if any(near(*p)[1] < 1500 for p in r[::3] + r[-1:])]
def inside(x, z, P):
    c = False
    for (x1, z1), (x2, z2) in zip(P, P[1:] + P[:1]):
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1: c = not c
    return c
GAP = 15 if STREET else 26 if MAIN == 'jackson' else 18; blocks = [line(b) for b in g['blocks']]; town = [h for h in g['b40'] if any(abs(b[0][0] - h[0]) < 400 and abs(b[0][1] - h[1]) < 400 and inside(h[0], h[1], b) for b in blocks) and near(h[0], h[1])[1] > GAP]
farm = [h for h in g['b40' if YEAR > 1935 else 'h80'] if near(h[0], h[1])[1] > 26 and not any(abs(h[0] - t[0]) < 60 and abs(h[1] - t[1]) < 60 and math.dist(h[:2], t[:2]) < 60 for t in town)]
T = json.load(open(GEO / 'trees-1940.json')); T = T if isinstance(T, list) else next(v for v in T.values() if isinstance(v, list)); print('trees', len(T), T[:3])
ground = Image.open(GEO / ('ground-1940.jpg' if YEAR > 1935 else 'ground-1910.jpg')).convert('RGB'); W, H = ground.size; px = np.asarray(ground.resize((W // 4, H // 4)))
def wet(x, z): i = int((x - f['x0']) / f['w'] * (W // 4 - 1)); j = int((z - f['z0']) / f['d'] * (H // 4 - 1)); q = px[min(max(j, 0), H // 4 - 1), min(max(i, 0), W // 4 - 1)].astype(int); return q[2] > q[0] + 12
trees = []
for t in T:
    x, z = (t[0], t[1]) if isinstance(t, list) else t['at']
    if 24 < near(x, z)[1] < 3200 and not wet(x, z): trees.append([round(x), round(z)])
if len(trees) > 6500: trees = rnd.sample(trees, 6500)
for i in range(round(110 * L / 1000)):  # fence rows and lone trees by the line, drawn for the look of it
    m = rnd.randrange(len(R)); o = rnd.choice([-1, 1]) * (22 + 300 * rnd.random() ** 1.3); a, b = R[max(0, m - 1)], R[min(len(R) - 1, m + 1)]; h = math.hypot(*(b - a)); x = R[m][0] - (b - a)[1] / h * o; z = R[m][1] + (b - a)[0] / h * o
    if not wet(x, z) and near(x, z)[1] > 18 and not any(math.dist((x, z), q[:2]) < 16 for q in town) and (not vx or math.dist((x, z), vx[0]) > 60): trees.append([round(x), round(z)])

# --- the painted ground with the 1880 roads drawn on it
dr = ImageDraw.Draw(ground); sx, sz = W / f['w'], H / f['d']
for r in roads: dr.line([((x - f['x0']) * sx, (z - f['z0']) * sz) for x, z in r], fill=(196, 178, 143), width=2)
if MAIN in ('jackson', 'wabash'): ground.save(OUT / ('ground-1940.jpg' if YEAR > 1935 else 'ground-1910.jpg'), quality=80 if YEAR > 1935 else 84, optimize=True)  # the other rides share the first

end = {1909: vx and vx[0][0] + 118, 1913: 10246}.get(YEAR, 1e9)  # how far east the Valley Line was open
flat = lambda A: [round(float(v), 1) for p in A for v in p]
data = {'frame': {k: f[k] for k in ('x0', 'z0', 'w', 'd')}, 'dem': {'nx': nx, 'nz': nz, 'min': round(float(Z.min()), 1), 'dm': [int(v) for v in np.round((Z - Z.min()) * 10).ravel()]},
  'route': flat(R), 'step': L / (len(R) - 1), 'grade': [round(float(v), 2) for v in prof], 'miles': round(L / MI, 3),
  'stops': stops, 'main': MAIN, 'valleyCross': vx and {'at': [round(v, 1) for v in vx[0]], 'dir': round(vx[1], 4)}, 'valley': [flat([q for q in valley if q[0] <= end])] if valley and MAIN != 'valley' else [], 'jackson': [flat(resample(jackson, 60)[0])] if MAIN != 'jackson' else [],
  'streetcar': [flat(line(s)) for s in g['streetcar']] if YEAR < 1918 else [], 'electric': [flat(line(s)) for s in g['electric']] if YEAR < 1918 and not STREET else [], 'wabash': [flat(line(w)) for w in g['wabash']] if MAIN != 'wabash' else [],
  'roads': [flat(r) for r in roads_near], 'farms': [round(v) for h in farm if lim(h[0], h[1], 4200) for v in h[:2]], 'town': [[round(v) for v in h] for h in town if lim(h[0], h[1])], 'trees': [v for t in trees for v in t]}
json.dump(data, open(OUT / f'{KEY}.json', 'w'), separators=(',', ':'))
print({k: len(v) for k, v in data.items() if hasattr(v, '__len__')}, 'relief', round(float(Z.min())), round(float(Z.max())), 'grade max %', round(100 * float(np.abs(np.diff(prof)).max()) / 25, 2))
