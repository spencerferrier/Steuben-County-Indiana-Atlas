"""Today's lakes in the county, from the USGS 3D Hydrography Program. Public domain. Writes evidence/lakes/today-8m.png, on the frame in HANDOFF.md.
Run: python scripts/lakes/fetch.py, then python scripts/lakes/change.py"""
import json, os, numpy as np, requests
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely.geometry import shape, Polygon
H = os.path.dirname(os.path.abspath(__file__)) + '/../../'; CX, CY = 666524.92, 4612124.58; T = from_origin(CX - 16702.5, CY + 13430.9, 8, 8)
C = Polygon([(CX + x, CY - z) for x, z in json.load(open(H + 'geo/county.json'))['outline']]).buffer(0); b, W = C.bounds, {}
for i in range(3):
    for j in range(3):
        e = (b[0] + (b[2] - b[0]) * i / 3, b[1] + (b[3] - b[1]) * j / 3, b[0] + (b[2] - b[0]) * (i + 1) / 3, b[1] + (b[3] - b[1]) * (j + 1) / 3); at = 0
        while True:
            f = requests.get('https://hydro.nationalmap.gov/arcgis/rest/services/3DHP_all/MapServer/60/query', params=dict(where='1=1', outFields='*', outSR=26916, f='geojson', geometry=','.join(map(str, e)), geometryType='esriGeometryEnvelope', inSR=26916, spatialRel='esriSpatialRelIntersects', resultOffset=at, resultRecordCount=1000), timeout=80).json()['features']; at += 1000
            for q in f: W[json.dumps(q['geometry'])[:150]] = q
            if len(f) < 1000: break
g = [(shape(f['geometry']).buffer(0), 1) for f in W.values() if 'ake' in str(f['properties'].get('featuretypelabel')) or f['properties'].get('gnisidlabel')]
s = (3357, 4175); m = rasterize(g, s, transform=T).astype(bool) & (rasterize([(C, 1)], s, transform=T) > 0); Image.fromarray(m.astype('u1') * 255).save(H + 'evidence/lakes/today-8m.png', optimize=True); print(len(g), 'lakes and ponds,', round(m.sum() * 64 / 4046.86), 'acres')
