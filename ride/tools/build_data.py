"""Makes ride/data from the county map and the Census Bureau's rail file. Run from anywhere: python3 ride/tools/build_data.py"""
import json, math, random
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
RIDE = Path(__file__).resolve().parents[1]; ROOT = RIDE.parent; GEO = ROOT / 'docs/geo'; OUT = RIDE / 'data'
g = json.load(open(GEO / 'county.json')); f = g['frame']; MI = 1609.344; rnd = random.Random(1909)

def loc(lon, lat):  # longitude and latitude to the county map's meters (UTM zone 16)
    a = 6378137; fl = 1 / 298.257222101; e2 = fl * (2 - fl); ep = e2 / (1 - e2); k = .9996; p = math.radians(lat); l = math.radians(lon + 87)
    N = a / math.sqrt(1 - e2 * math.sin(p) ** 2); T = math.tan(p) ** 2; C = ep * math.cos(p) ** 2; A = l * math.cos(p)
    M = a * ((1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256) * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * p) + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * p) - (35 * e2 ** 3 / 3072) * math.sin(6 * p))
    x = k * N * (A + (1 - T + C) * A ** 3 / 6 + (5 - 18 * T + T * T + 72 * C - 58 * ep) * A ** 5 / 120) + 500000
    y = k * (M + N * math.tan(p) * (A * A / 2 + (5 - T + 9 * C + 4 * C * C) * A ** 4 / 24 + (61 - 58 * T + T * T + 600 * C - 330 * ep) * A ** 6 / 720))
    return x - f['cx'], -(y - f['cy'])

# --- the line, joined end to end from Ray south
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
(ax, az), (bx, bz) = route[-3], route[-1]; h = math.dist((ax, az), (bx, bz)); route.append((bx + (bx - ax) / h * 420, bz + (bz - az) / h * 420))  # and past the Wabash crossing
def resample(P, step):
    d = [0]
    for a, b in zip(P, P[1:]): d.append(d[-1] + math.dist(a, b))
    n = max(1, round(d[-1] / step)); s = np.linspace(0, d[-1], n + 1); A = np.array(P); return np.c_[np.interp(s, d, A[:, 0]), np.interp(s, d, A[:, 1])], d[-1]
R, L = resample(route, 25)
for _ in range(6): R[1:-1] = R[:-2] * .25 + R[1:-1] * .5 + R[2:] * .25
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

line = lambda o: o['line'] if isinstance(o, dict) else o
def cross(A, B):
    for a, b in zip(A, A[1:]):
        for c, e in zip(B, B[1:]):
            D = (b[0] - a[0]) * (e[1] - c[1]) - (b[1] - a[1]) * (e[0] - c[0])
            if abs(D) < 1e-9: continue
            t = ((c[0] - a[0]) * (e[1] - c[1]) - (c[1] - a[1]) * (e[0] - c[0])) / D; u = ((c[0] - a[0]) * (b[1] - a[1]) - (c[1] - a[1]) * (b[0] - a[0])) / D
            if 0 <= t <= 1 and 0 <= u <= 1: return [a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])], math.atan2(e[1] - c[1], e[0] - c[0])
RL = R.tolist(); vx = next(filter(None, (cross(RL, line(v)) for v in g['valley']))); wx = next(filter(None, (cross(RL, line(w)) for w in g['wabash']))); ex = next(filter(None, (cross(RL, line(e)) for e in g['electric'])), None)
print('Ray, at the state line, mile', round(near(*start)[0] / MI, 2)); print('miles', round(L / MI, 2), '| Valley Line crossing at mile', round(near(*vx[0])[0] / MI, 2), [round(v) for v in vx[0]], '| Wabash at', round(near(*wx[0])[0] / MI, 2), '| electric cars at', ex and round(near(*ex[0])[0] / MI, 2))
for t in g['towns']:
    s, o = near(*t['at'])
    if o < 2600: print('  ', t['name'], 'mile', round(s / MI, 2), 'off', round(o), 'm')

# --- roads of the 1880 atlas, houses, trees
lim = lambda x, z, m=2600: near(x, z)[1] < m
roads = [[[round(a) for a in p] for p in line(r)] for r in g['road80']]
roads_near = [r for r in roads if any(near(*p)[1] < 1500 for p in r[::3] + r[-1:])]
def inside(x, z, P):
    c = False
    for (x1, z1), (x2, z2) in zip(P, P[1:] + P[:1]):
        if (z1 > z) != (z2 > z) and x < (x2 - x1) * (z - z1) / (z2 - z1) + x1: c = not c
    return c
blocks = [line(b) for b in g['blocks']]; town = [h for h in g['b40'] if any(abs(b[0][0] - h[0]) < 400 and abs(b[0][1] - h[1]) < 400 and inside(h[0], h[1], b) for b in blocks) and near(h[0], h[1])[1] > 26]
farm = [h for h in g['h80'] if near(h[0], h[1])[1] > 26 and not any(math.dist(h[:2], t[:2]) < 60 for t in town)]
T = json.load(open(GEO / 'trees-1940.json')); T = T if isinstance(T, list) else next(v for v in T.values() if isinstance(v, list)); print('trees', len(T), T[:3])
ground = Image.open(GEO / 'ground-1910.jpg').convert('RGB'); W, H = ground.size; px = np.asarray(ground.resize((W // 4, H // 4)))
def wet(x, z): i = int((x - f['x0']) / f['w'] * (W // 4 - 1)); j = int((z - f['z0']) / f['d'] * (H // 4 - 1)); q = px[min(max(j, 0), H // 4 - 1), min(max(i, 0), W // 4 - 1)].astype(int); return q[2] > q[0] + 12
trees = []
for t in T:
    x, z = (t[0], t[1]) if isinstance(t, list) else t['at']
    if 24 < near(x, z)[1] < 3200 and not wet(x, z): trees.append([round(x), round(z)])
if len(trees) > 6500: trees = rnd.sample(trees, 6500)
for i in range(3400):  # fence rows and lone trees by the line, drawn for the look of it
    m = rnd.randrange(len(R)); o = rnd.choice([-1, 1]) * (22 + 300 * rnd.random() ** 1.3); a, b = R[max(0, m - 1)], R[min(len(R) - 1, m + 1)]; h = math.hypot(*(b - a)); x = R[m][0] - (b - a)[1] / h * o; z = R[m][1] + (b - a)[0] / h * o
    if not wet(x, z) and near(x, z)[1] > 18 and not any(math.dist((x, z), q[:2]) < 16 for q in town) and math.dist((x, z), vx[0]) > 60: trees.append([round(x), round(z)])

# --- the painted ground with the 1880 roads drawn on it
dr = ImageDraw.Draw(ground); sx, sz = W / f['w'], H / f['d']
for r in roads: dr.line([((x - f['x0']) * sx, (z - f['z0']) * sz) for x, z in r], fill=(196, 178, 143), width=2)
ground.save(OUT / 'ground.jpg', quality=84, optimize=True)

vj = vx[0][0]; west = [[p for p in line(v) if p[0] <= vj + 1] for v in g['valley']]; west = [[[round(a, 1) for a in p] for p in v] for v in west if len(v) > 1]
flat = lambda A: [round(float(v), 1) for p in A for v in p]
data = {'frame': {k: f[k] for k in ('x0', 'z0', 'w', 'd')}, 'dem': {'nx': nx, 'nz': nz, 'min': round(float(Z.min()), 1), 'dm': [int(v) for v in np.round((Z - Z.min()) * 10).ravel()]},
  'route': flat(R), 'step': L / (len(R) - 1), 'grade': [round(float(v), 2) for v in prof], 'miles': round(L / MI, 3),
  'valley': [flat(v) for v in west], 'valleyCross': {'at': [round(v, 1) for v in vx[0]], 'dir': round(vx[1], 4)}, 'streetcar': [flat(line(s)) for s in g['streetcar']], 'electric': [flat(line(s)) for s in g['electric']], 'wabash': [flat(line(w)) for w in g['wabash']],
  'roads': [flat(r) for r in roads_near], 'farms': [round(v) for h in farm if lim(h[0], h[1], 4200) for v in h[:2]], 'town': [[round(v) for v in h] for h in town if lim(h[0], h[1])], 'trees': [v for t in trees for v in t]}
json.dump(data, open(OUT / 'county-1909.json', 'w'), separators=(',', ':'))
print({k: len(v) for k, v in data.items() if hasattr(v, '__len__')}, 'relief', round(float(Z.min())), round(float(Z.max())), 'grade max %', round(100 * float(np.abs(np.diff(prof)).max()) / 25, 2))
