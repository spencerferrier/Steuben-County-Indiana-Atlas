"""Watershed boundaries (WBD, 10-digit) that touch the county, from the USGS. Public domain. After 20_water.py in Watersheds 3D.
Run: python scripts/watersheds/fetch.py   Writes evidence/watersheds/wbd-huc10.json, in UTM 16N meters."""
import json, os, urllib.parse, urllib.request
Q = dict(geometry='-85.25,41.48,-84.75,41.80', geometryType='esriGeometryEnvelope', inSR=4326, spatialRel='esriSpatialRelIntersects', outFields='huc10,name,areasqkm,loaddate', outSR=26916, f='geojson')
U = 'https://hydro.nationalmap.gov/arcgis/rest/services/wbd/MapServer/5/query?' + urllib.parse.urlencode(Q)
D = json.load(urllib.request.urlopen(U, timeout=90)); assert D['features']
O = os.path.join(os.path.dirname(__file__), '../../evidence/watersheds/wbd-huc10.json'); r = lambda c: [r(q) for q in c] if isinstance(c[0], list) else [round(c[0], 1), round(c[1], 1)]
for f in D['features']: f['geometry']['coordinates'] = r(f['geometry']['coordinates']); f.pop('id', None)
json.dump(D, open(O, 'w'), separators=(',', ':')); print([(f['properties']['huc10'], f['properties']['name']) for f in D['features']])
